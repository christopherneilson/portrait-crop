"""Debug overlays and crop metadata JSON."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import cv2

from portrait_crop.types import CropOptions, CropResult


def draw_debug_overlay(image_bgr, crop: CropResult, output_path: Path) -> None:
    vis = image_bgr.copy()
    g = crop.geometry
    cv2.rectangle(
        vis,
        (int(g.left), int(g.top)),
        (int(g.right), int(g.bottom)),
        (0, 255, 0),
        2,
    )
    cv2.rectangle(vis, (crop.x1, crop.y1), (crop.x2, crop.y2), (0, 0, 255), 2)
    cv2.circle(vis, (int(g.eye_cx), int(g.eye_cy)), 4, (255, 255, 0), -1)
    cv2.line(
        vis,
        (crop.x1, int(g.forehead_y)),
        (crop.x2, int(g.forehead_y)),
        (0, 255, 255),
        1,
    )
    cv2.line(vis, (crop.x1, int(g.chin_y)), (crop.x2, int(g.chin_y)), (0, 255, 255), 1)
    label = f"det={g.detector}"
    cv2.putText(
        vis,
        label,
        (crop.x1 + 4, max(20, crop.y1 + 20)),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (255, 255, 255),
        1,
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(output_path), vis)


def crop_metadata(crop: CropResult, options: CropOptions) -> dict[str, Any]:
    g = crop.geometry
    return {
        "crop": {"x1": crop.x1, "y1": crop.y1, "x2": crop.x2, "y2": crop.y2, "side": crop.side},
        "geometry": {
            "detector": g.detector,
            "eye_cx": g.eye_cx,
            "eye_cy": g.eye_cy,
            "forehead_y": g.forehead_y,
            "chin_y": g.chin_y,
            "face_w": g.face_w,
            "face_h": g.face_h,
        },
        "options": {
            "output_size": options.output_size,
            "target_face_center_y": options.target_face_center_y,
            "background": options.background,
            "adjustment_level": options.adjustment_level,
        },
    }
