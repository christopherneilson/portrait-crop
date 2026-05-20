"""Build CropOptions from preset name and overrides."""

from __future__ import annotations

from portrait_crop.presets import PRESETS
from portrait_crop.types import CropOptions


def resolve_options(
    preset: str = "balanced",
    *,
    output_size: int | None = None,
    target_face_center_y: float | None = None,
    background: str | None = None,
    adjustment_level: str | None = None,
    output_format: str | None = None,
    quality: int | None = None,
) -> CropOptions:
    if preset not in PRESETS:
        raise ValueError(f"Unknown preset: {preset}. Choose from {sorted(PRESETS)}")
    base = PRESETS[preset]
    return CropOptions(
        output_size=output_size if output_size is not None else base.output_size,
        margin=base.margin,
        target_face_center_y=(
            target_face_center_y
            if target_face_center_y is not None
            else base.target_face_center_y
        ),
        background=background if background is not None else base.background,
        adjustment_level=(
            adjustment_level if adjustment_level is not None else base.adjustment_level
        ),
        output_format=output_format if output_format is not None else base.output_format,
        quality=quality if quality is not None else base.quality,
    )
