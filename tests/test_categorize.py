"""Categorization tests."""

from portrait_crop.categorize import classify_portrait
from portrait_crop.validate import ValidationResult


def test_classify_unreadable(tmp_path):
    report = classify_portrait(tmp_path / "nope.png")
    assert report.category == "unreadable"


def test_classify_ready_from_validation(monkeypatch, tmp_path):
    path = tmp_path / "ok.png"
    path.write_bytes(b"\x89PNG\r\n\x1a\n")  # invalid but we mock validate

    fake = ValidationResult(
        path=str(path),
        ok=True,
        width=100,
        height=100,
        face_center_y_ratio=0.47,
        top_margin_ratio=0.12,
        detector="haar",
        issues=[],
    )

    import portrait_crop.categorize as cat

    monkeypatch.setattr(cat, "validate_one", lambda *a, **k: fake)
    report = classify_portrait(path)
    assert report.category == "ready"
    assert "detector:haar" in report.tags


def test_classify_fallback(monkeypatch, tmp_path):
    path = tmp_path / "fb.png"
    path.touch()
    fake = ValidationResult(
        path=str(path),
        ok=True,
        width=100,
        height=100,
        face_center_y_ratio=0.35,
        top_margin_ratio=0.05,
        detector="fallback",
        issues=[],
    )
    import portrait_crop.categorize as cat

    monkeypatch.setattr(cat, "validate_one", lambda *a, **k: fake)
    report = classify_portrait(path)
    assert report.category == "fallback_detection"
