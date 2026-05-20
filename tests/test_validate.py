"""Validation tests."""

import numpy as np
import cv2
from pathlib import Path

from portrait_crop.validate import validate_one, DEFAULT_CENTER_Y_MAX


def test_validate_unreadable(tmp_path: Path):
    result = validate_one(tmp_path / "missing.png")
    assert not result.ok
    assert "unreadable" in result.issues


def test_validate_synthetic_portrait(tmp_path: Path):
    """Simple gradient image — may use fallback detector; should not crash."""
    img = np.zeros((200, 200, 3), dtype=np.uint8)
    cv2.rectangle(img, (60, 50), (140, 160), (180, 160, 140), -1)
    path = tmp_path / "test.png"
    cv2.imwrite(str(path), img)
    result = validate_one(path)
    assert result.width == 200
    assert result.detector in ("haar", "fallback", "landmarks", "none")


def test_default_center_y_max_is_525():
    assert DEFAULT_CENTER_Y_MAX == 0.525
