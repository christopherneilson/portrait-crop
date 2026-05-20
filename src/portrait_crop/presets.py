"""Framing presets for portrait crops."""

from __future__ import annotations

from portrait_crop.types import CropOptions, MarginProfile

PRESETS: dict[str, CropOptions] = {
    "tight": CropOptions(
        output_size=420,
        margin=MarginProfile(
            top_above_forehead=0.42,
            side=0.28,
            bottom_below_chin=0.32,
            min_top_px=10,
            min_side_px=8,
        ),
        target_face_center_y=0.46,
    ),
    "balanced": CropOptions(
        output_size=700,
        margin=MarginProfile(
            top_above_forehead=0.58,
            side=0.38,
            bottom_below_chin=0.50,
            min_top_px=14,
            min_side_px=12,
        ),
        target_face_center_y=0.48,
    ),
    "loose": CropOptions(
        output_size=700,
        margin=MarginProfile(
            top_above_forehead=0.75,
            side=0.50,
            bottom_below_chin=0.70,
            min_top_px=18,
            min_side_px=16,
        ),
        target_face_center_y=0.48,
    ),
    "thumbnail": CropOptions(
        output_size=420,
        margin=MarginProfile(
            top_above_forehead=0.48,
            side=0.30,
            bottom_below_chin=0.38,
            min_top_px=10,
            min_side_px=8,
        ),
        target_face_center_y=0.46,
    ),
}
