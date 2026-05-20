"""Safe square crop with margin invariants."""

from __future__ import annotations

import numpy as np

from portrait_crop.types import CropResult, FaceGeometry, MarginProfile


def _extra_hair_pad(geo: FaceGeometry) -> float:
    fh = max(geo.face_h, 1.0)
    if geo.detector == "haar":
        return fh * 0.10
    if geo.detector == "fallback":
        return fh * 0.12
    return fh * 0.05


def _effective_forehead_y(geo: FaceGeometry) -> float:
    return geo.forehead_y - _extra_hair_pad(geo)


def compute_safe_square_crop(
    geo: FaceGeometry,
    img_w: int,
    img_h: int,
    margin: MarginProfile,
    target_face_center_y: float,
) -> CropResult:
    """
    Build square crop that:
    - never clips above estimated forehead (with margin)
    - keeps face horizontally centered on eyes
    - places face vertical center at target_face_center_y in the output square
    """
    fw = max(geo.face_w, 1.0)
    fh = max(geo.face_h, 1.0)
    eff_forehead = _effective_forehead_y(geo)
    face_center_y = (eff_forehead + geo.chin_y) / 2.0

    top_margin = max(margin.min_top_px, fh * margin.top_above_forehead)
    side_margin = max(margin.min_side_px, fw * margin.side)
    bottom_margin = fh * margin.bottom_below_chin

    content_top = eff_forehead - top_margin
    if content_top < 0:
        eff_forehead = geo.top
        top_margin = min(top_margin, max(4.0, eff_forehead * 0.5))
        content_top = max(0.0, eff_forehead - top_margin)
    content_bottom = geo.chin_y + bottom_margin
    content_left = geo.eye_cx - fw / 2.0 - side_margin
    content_right = geo.eye_cx + fw / 2.0 + side_margin

    req_x1 = int(np.floor(content_left))
    req_y1 = int(np.floor(content_top))
    req_x2 = int(np.ceil(content_right))
    req_y2 = int(np.ceil(content_bottom))

    min_side = max(req_y2 - req_y1, req_x2 - req_x1, 120)
    side = int(min_side)
    max_side = min(img_w, img_h)

    y1 = 0
    x1 = 0
    for _ in range(20):
        y1_ideal = face_center_y - target_face_center_y * side
        y1 = int(np.floor(min(y1_ideal, req_y1)))

        if y1 + side < req_y2:
            side = req_y2 - y1

        center_ratio = (face_center_y - y1) / side
        if center_ratio < target_face_center_y - 0.012:
            deficit_px = int((target_face_center_y - center_ratio) * side) + max(8, int(fh * 0.10))
            side = min(side + deficit_px, max_side)
            if side >= max_side:
                break
            continue
        break

    x1_ideal = geo.eye_cx - side / 2.0
    x1 = int(np.round(x1_ideal))
    if x1 > req_x1:
        x1 = req_x1
    if x1 + side < req_x2:
        x1 = req_x2 - side

    x1 = max(0, min(x1, img_w - side))
    y1 = max(0, min(y1, img_h - side))

    if x1 + side > img_w:
        side = img_w - x1
    if y1 + side > img_h:
        side = img_h - y1
    side = max(120, side)

    x2 = x1 + side
    y2 = y1 + side

    return CropResult(x1=x1, y1=y1, x2=x2, y2=y2, side=side, geometry=geo)
