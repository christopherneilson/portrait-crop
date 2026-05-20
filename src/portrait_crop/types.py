"""Shared datatypes for portrait cropping."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class MarginProfile:
    """Fractions relative to detected face width/height."""

    top_above_forehead: float = 0.55
    side: float = 0.35
    bottom_below_chin: float = 0.45
    min_top_px: int = 12
    min_side_px: int = 10


@dataclass(frozen=True)
class CropOptions:
    output_size: int = 700
    margin: MarginProfile = field(default_factory=MarginProfile)
    target_face_center_y: float = 0.47
    background: str = "remove"  # remove | keep
    adjustment_level: str = "light"  # none | light | medium | strong
    output_format: str = "png"
    quality: int = 90


@dataclass
class FaceGeometry:
    """Detected face anchors in source image coordinates."""

    left: float
    top: float
    right: float
    bottom: float
    eye_cx: float
    eye_cy: float
    chin_y: float
    forehead_y: float
    face_w: float
    face_h: float
    detector: str  # landmarks | haar | fallback


@dataclass
class CropResult:
    x1: int
    y1: int
    x2: int
    y2: int
    side: int
    geometry: FaceGeometry
