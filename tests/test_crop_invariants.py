"""Crop invariant tests."""

from portrait_crop.crop import _effective_forehead_y, compute_safe_square_crop
from portrait_crop.types import FaceGeometry, MarginProfile


def _sample_geometry() -> FaceGeometry:
    return FaceGeometry(
        left=100.0,
        top=80.0,
        right=200.0,
        bottom=220.0,
        eye_cx=150.0,
        eye_cy=120.0,
        chin_y=230.0,
        forehead_y=70.0,
        face_w=100.0,
        face_h=150.0,
        detector="haar",
    )


def test_crop_includes_forehead_margin():
    geo = _sample_geometry()
    margin = MarginProfile(top_above_forehead=0.5, min_top_px=20)
    crop = compute_safe_square_crop(geo, 400, 400, margin, target_face_center_y=0.48)
    eff_forehead = _effective_forehead_y(geo)
    top_margin = max(margin.min_top_px, geo.face_h * margin.top_above_forehead)
    required_top = max(0.0, eff_forehead - top_margin)
    assert crop.y1 <= int(required_top) + 1


def test_crop_is_square():
    geo = _sample_geometry()
    crop = compute_safe_square_crop(geo, 500, 500, MarginProfile(), 0.48)
    assert crop.x2 - crop.x1 == crop.y2 - crop.y1


def test_crop_within_image_bounds():
    geo = _sample_geometry()
    crop = compute_safe_square_crop(geo, 300, 300, MarginProfile(), 0.48)
    assert crop.x1 >= 0
    assert crop.y1 >= 0
    assert crop.x2 <= 300
    assert crop.y2 <= 300
