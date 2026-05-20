"""Validate face-centered portrait outputs."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import List, Optional

import cv2
import numpy as np

from portrait_crop.detect import detect_face_geometry

# Aligned defaults: function and CLI both use 0.525 max center
DEFAULT_CENTER_Y_MIN = 0.42
DEFAULT_CENTER_Y_MAX = 0.525
DEFAULT_MIN_TOP_MARGIN = 0.08


@dataclass
class ValidationResult:
    path: str
    ok: bool
    width: int
    height: int
    face_center_y_ratio: Optional[float]
    top_margin_ratio: Optional[float]
    detector: str
    issues: List[str]

    def to_dict(self) -> dict:
        return asdict(self)


def validate_one(
    path: Path,
    center_y_min: float = DEFAULT_CENTER_Y_MIN,
    center_y_max: float = DEFAULT_CENTER_Y_MAX,
    min_top_margin: float = DEFAULT_MIN_TOP_MARGIN,
) -> ValidationResult:
    issues: List[str] = []
    bgr = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    if bgr is None:
        return ValidationResult(
            path=str(path),
            ok=False,
            width=0,
            height=0,
            face_center_y_ratio=None,
            top_margin_ratio=None,
            detector="none",
            issues=["unreadable"],
        )

    if bgr.ndim == 3 and bgr.shape[2] == 4:
        bgr = cv2.cvtColor(bgr, cv2.COLOR_BGRA2BGR)
    h, w = bgr.shape[:2]

    geo = detect_face_geometry(bgr)
    trust_position = geo.detector != "fallback"

    fh = max(geo.face_h, 1.0)
    if geo.detector in ("haar", "fallback"):
        forehead_y = geo.forehead_y - 0.14 * fh
    else:
        forehead_y = geo.forehead_y
    face_center_y = (forehead_y + geo.chin_y) / 2.0 / h
    top_margin = forehead_y / h

    headroom_locked = top_margin < 0.02
    effective_min_top = 0.0 if headroom_locked else min_top_margin

    if trust_position:
        if face_center_y < center_y_min:
            issues.append(f"face_too_high (y={face_center_y:.3f} < {center_y_min})")
        if face_center_y > center_y_max:
            issues.append(f"face_too_low (y={face_center_y:.3f} > {center_y_max})")
        if top_margin < effective_min_top:
            issues.append(f"low_top_margin (margin={top_margin:.3f} < {effective_min_top})")
        if forehead_y < h * 0.02 and geo.top < h * 0.015:
            issues.append("possible_head_cutoff")

    if not trust_position and len(bgr.shape) == 3:
        gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
        ys = np.where(gray > 12)[0]
        if ys.size and ys.min() < h * 0.03:
            issues.append("possible_head_cutoff")

    ok = len(issues) == 0
    return ValidationResult(
        path=str(path),
        ok=ok,
        width=w,
        height=h,
        face_center_y_ratio=round(face_center_y, 4),
        top_margin_ratio=round(top_margin, 4),
        detector=geo.detector,
        issues=issues,
    )
