"""Face detection: landmarks (optional), Haar cascades, deterministic fallback."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import cv2
import numpy as np

from portrait_crop.types import FaceGeometry


def _score_face_candidate(x: int, y: int, fw: int, fh: int, img_w: int, img_h: int) -> float:
    area = fw * fh
    cx = x + fw / 2.0
    cy = y + fh / 2.0
    dist = ((cx - img_w / 2.0) ** 2 + (cy - img_h / 2.0) ** 2) ** 0.5
    return area - 0.35 * dist


def detect_face_haar(gray: np.ndarray) -> Optional[tuple[int, int, int, int]]:
    h, w = gray.shape[:2]
    cascade_names = [
        "haarcascade_frontalface_default.xml",
        "haarcascade_frontalface_alt2.xml",
        "haarcascade_profileface.xml",
    ]
    detections: list[tuple[int, int, int, int, float]] = []
    for name in cascade_names:
        detector = cv2.CascadeClassifier(cv2.data.haarcascades + name)
        if detector.empty():
            continue
        faces = detector.detectMultiScale(
            gray, scaleFactor=1.08, minNeighbors=5, minSize=(60, 60)
        )
        for x, y, fw, fh in faces:
            detections.append(
                (int(x), int(y), int(fw), int(fh), _score_face_candidate(x, y, fw, fh, w, h))
            )

    if not detections:
        return None
    best = max(detections, key=lambda d: d[4])
    return best[0], best[1], best[2], best[3]


def detect_face_landmarks(gray: np.ndarray) -> Optional[FaceGeometry]:
    """Use OpenCV FaceMark LBF if contrib + model file are available."""
    if not hasattr(cv2, "face"):
        return None
    model_dir = Path(cv2.data.haarcascades).parent / "lbfmodel"
    model_path = model_dir / "lbfmodel.yaml"
    if not model_path.exists():
        return None

    bbox = detect_face_haar(gray)
    if bbox is None:
        return None

    x, y, fw, fh = bbox
    facemark = cv2.face.createFacemarkLBF()
    facemark.loadModel(str(model_path))

    rects = np.array([[x, y, fw, fh]], dtype=np.int32)
    ok, landmarks = facemark.fit(gray, rects)
    if not ok or landmarks is None:
        return None

    pts = landmarks[0][0]
    xs = pts[:, 0]
    ys = pts[:, 1]
    left, right = float(xs.min()), float(xs.max())
    top, bottom = float(ys.min()), float(ys.max())
    face_w = right - left
    face_h = bottom - top

    eye_pts = pts[36:48] if len(pts) >= 48 else pts[: max(1, len(pts) // 3)]
    eye_cx = float(eye_pts[:, 0].mean())
    eye_cy = float(eye_pts[:, 1].mean())

    return FaceGeometry(
        left=left,
        top=top,
        right=right,
        bottom=bottom,
        eye_cx=eye_cx,
        eye_cy=eye_cy,
        chin_y=bottom,
        forehead_y=top,
        face_w=face_w,
        face_h=face_h,
        detector="landmarks",
    )


def geometry_from_bbox(x: int, y: int, fw: int, fh: int) -> FaceGeometry:
    left = float(x)
    top = float(y)
    right = float(x + fw)
    bottom = float(y + fh)
    face_w = right - left
    face_h = bottom - top
    eye_cx = left + face_w * 0.5
    eye_cy = top + face_h * 0.42
    forehead_y = top - 0.14 * face_h
    chin_y = bottom + 0.06 * face_h
    return FaceGeometry(
        left=left,
        top=top,
        right=right,
        bottom=bottom,
        eye_cx=eye_cx,
        eye_cy=eye_cy,
        chin_y=chin_y,
        forehead_y=forehead_y,
        face_w=face_w,
        face_h=face_h,
        detector="haar",
    )


def geometry_fallback(img_w: int, img_h: int) -> FaceGeometry:
    side = min(img_w, img_h)
    cx = img_w / 2.0
    cy = img_h * 0.36
    face_w = side * 0.42
    face_h = side * 0.52
    left = cx - face_w / 2
    top = cy - face_h * 0.45
    return FaceGeometry(
        left=left,
        top=top,
        right=left + face_w,
        bottom=top + face_h,
        eye_cx=cx,
        eye_cy=top + face_h * 0.42,
        chin_y=top + face_h,
        forehead_y=top,
        face_w=face_w,
        face_h=face_h,
        detector="fallback",
    )


def detect_face_geometry(image_bgr: np.ndarray) -> FaceGeometry:
    gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)
    h, w = gray.shape[:2]

    geo = detect_face_landmarks(gray)
    if geo is not None:
        return geo

    bbox = detect_face_haar(gray)
    if bbox is not None:
        return geometry_from_bbox(*bbox)

    return geometry_fallback(w, h)
