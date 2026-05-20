"""Portrait processing: crop, background removal, refine framing, save."""

from __future__ import annotations

import io
import json
from pathlib import Path
from typing import Optional

import cv2
import numpy as np
from PIL import Image, ImageFilter, ImageOps

from portrait_crop.crop import compute_safe_square_crop
from portrait_crop.debug import crop_metadata, draw_debug_overlay
from portrait_crop.detect import detect_face_geometry
from portrait_crop.types import CropOptions, CropResult


def _pil_to_bgr(pil_image: Image.Image) -> np.ndarray:
    rgba = pil_image.convert("RGBA")
    arr = np.array(rgba)
    return cv2.cvtColor(arr, cv2.COLOR_RGBA2BGR)


def _content_top_ratio(pil_image: Image.Image) -> float:
    rgba = pil_image.convert("RGBA")
    arr = np.array(rgba)
    h = arr.shape[0]
    alpha = arr[:, :, 3]
    if alpha.max() > 20:
        mask = alpha > 20
    else:
        mask = np.any(arr[:, :, :3] < 248, axis=2)
    rows = np.where(mask.any(axis=1))[0]
    if len(rows) == 0:
        return 0.5
    return rows[0] / h


def _output_face_metrics(pil_image: Image.Image) -> tuple[float, float, str]:
    bgr = _pil_to_bgr(pil_image)
    h = bgr.shape[0]
    geo = detect_face_geometry(bgr)
    if geo.detector in ("haar", "fallback"):
        fh = max(geo.face_h, 1.0)
        forehead = geo.forehead_y - 0.14 * fh
    else:
        forehead = geo.forehead_y
    face_center = (forehead + geo.chin_y) / 2.0 / h
    top_margin = forehead / h
    return face_center, top_margin, geo.detector


def refine_output_framing(
    pil_image: Image.Image,
    target_center_y: float = 0.47,
    min_center_y: float = 0.42,
    max_center_y: float = 0.52,
    min_top_margin: float = 0.09,
    _depth: int = 0,
) -> Image.Image:
    if _depth > 5:
        return pil_image

    size = pil_image.size[0]
    if pil_image.size[1] != size:
        pil_image = pil_image.resize((size, size), Image.Resampling.LANCZOS)

    face_center, top_margin, detector = _output_face_metrics(pil_image)
    content_top = _content_top_ratio(pil_image)
    headroom_locked = content_top <= 0.05
    effective_min_top = 0.05 if headroom_locked else min_top_margin

    if min_center_y <= face_center <= max_center_y and top_margin >= effective_min_top:
        return pil_image
    if headroom_locked and 0.40 <= face_center <= 0.54:
        return pil_image

    shift_y = 0
    scale = 1.0

    if face_center < min_center_y or top_margin < effective_min_top:
        if detector == "fallback":
            shift_y = int(size * 0.16)
            scale = 0.80
            new_side = max(int(size * scale), 1)
            resized = pil_image.resize((new_side, new_side), Image.Resampling.LANCZOS)
            canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            paste_x = (size - new_side) // 2
            paste_y = max(0, min(shift_y, size - new_side))
            canvas.paste(resized, (paste_x, paste_y), resized)
            return canvas
        shift_center = int((min_center_y - face_center) * size) if face_center < min_center_y else 0
        shift_top = (
            int((effective_min_top - top_margin) * size)
            if top_margin < effective_min_top and not headroom_locked
            else 0
        )
        shift_y = max(shift_center, shift_top, 0)
        available = max(size - shift_y, int(size * 0.55))
        scale = available / size
    elif face_center > max_center_y:
        shift_y = -int((face_center - max_center_y) * size)
        available = max(size + shift_y, int(size * 0.55))
        scale = available / size

    if shift_y == 0 and scale >= 0.999:
        return pil_image

    new_side = max(int(size * scale), 1)
    resized = pil_image.resize((new_side, new_side), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    paste_x = (size - new_side) // 2
    paste_y = max(0, min(shift_y, size - new_side))
    canvas.paste(resized, (paste_x, paste_y), resized)
    return refine_output_framing(
        canvas,
        target_center_y=target_center_y,
        min_center_y=min_center_y,
        max_center_y=max_center_y,
        min_top_margin=min_top_margin,
        _depth=_depth + 1,
    )


def finalize_portrait_framing(pil_image: Image.Image, min_center_y: float = 0.44) -> Image.Image:
    face_center, top_margin, _det = _output_face_metrics(pil_image)
    if _content_top_ratio(pil_image) <= 0.05 and 0.40 <= face_center <= 0.54:
        return pil_image
    if face_center >= min_center_y and top_margin >= 0.08:
        return pil_image
    if top_margin >= 0.12 and face_center < min_center_y:
        return pil_image

    size = pil_image.size[0]
    scale = 0.76
    new_side = max(int(size * scale), 1)
    resized = pil_image.resize((new_side, new_side), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    paste_y = int(size * 0.18)
    canvas.paste(resized, ((size - new_side) // 2, paste_y), resized)
    return canvas


def remove_background_rgba(pil_image: Image.Image) -> Image.Image:
    try:
        from rembg import remove
    except ImportError as e:
        raise ImportError(
            "Background removal requires rembg. Install with: pip install 'portrait-crop[bg]'"
        ) from e
    src_io = io.BytesIO()
    pil_image.save(src_io, format="PNG")
    out_bytes = remove(src_io.getvalue())
    return Image.open(io.BytesIO(out_bytes)).convert("RGBA")


def apply_adjustments(img: Image.Image, level: str) -> Image.Image:
    alpha = None
    if img.mode == "RGBA":
        alpha = img.split()[-1]
        work = img.convert("RGB")
    else:
        work = img

    if level == "none":
        out = work
    elif level == "light":
        out = ImageOps.autocontrast(work, cutoff=0.5)
        out = out.filter(ImageFilter.UnsharpMask(radius=0.8, percent=105, threshold=2))
    elif level == "medium":
        out = ImageOps.autocontrast(work, cutoff=1.2)
        out = out.filter(ImageFilter.UnsharpMask(radius=1.0, percent=120, threshold=2))
    elif level == "strong":
        out = ImageOps.autocontrast(work, cutoff=2.0)
        out = out.filter(ImageFilter.UnsharpMask(radius=1.2, percent=135, threshold=2))
    else:
        raise ValueError(f"Unknown adjustment level: {level}")

    if alpha is not None:
        out_rgba = out.convert("RGBA")
        out_rgba.putalpha(alpha)
        return out_rgba
    return out


def process_image(
    input_path: Path,
    output_path: Path,
    options: CropOptions,
    debug_overlay_path: Optional[Path] = None,
    metadata_path: Optional[Path] = None,
) -> CropResult:
    image_bgr = cv2.imread(str(input_path))
    if image_bgr is None:
        raise RuntimeError(f"Could not read input image: {input_path}")

    h, w = image_bgr.shape[:2]
    geo = detect_face_geometry(image_bgr)
    crop = compute_safe_square_crop(geo, w, h, options.margin, options.target_face_center_y)

    crop_bgr = image_bgr[crop.y1 : crop.y2, crop.x1 : crop.x2]
    crop_rgb = cv2.cvtColor(crop_bgr, cv2.COLOR_BGR2RGB)
    pil = Image.fromarray(crop_rgb).resize(
        (options.output_size, options.output_size), Image.Resampling.LANCZOS
    )

    if options.background == "remove":
        pil_rgba = remove_background_rgba(pil)
    else:
        pil_rgba = pil.convert("RGBA")

    pil_rgba = apply_adjustments(pil_rgba, options.adjustment_level)
    pil_rgba = refine_output_framing(
        pil_rgba,
        target_center_y=options.target_face_center_y,
        min_center_y=0.44,
        max_center_y=0.525,
        min_top_margin=0.09,
    )
    pil_rgba = finalize_portrait_framing(pil_rgba, min_center_y=0.44)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    if options.output_format == "png":
        pil_rgba.save(output_path, format="PNG", optimize=True)
    elif options.output_format == "webp":
        pil_rgba.save(output_path, format="WEBP", quality=options.quality, method=6)
    elif options.output_format == "jpg":
        background = Image.new("RGB", pil_rgba.size, (255, 255, 255))
        if pil_rgba.mode == "RGBA":
            background.paste(pil_rgba, mask=pil_rgba.split()[-1])
        else:
            background.paste(pil_rgba)
        background.save(output_path, format="JPEG", quality=options.quality, optimize=True)
    else:
        raise ValueError(f"Unknown output format: {options.output_format}")

    if debug_overlay_path:
        draw_debug_overlay(image_bgr, crop, debug_overlay_path)

    if metadata_path:
        metadata_path.write_text(
            json.dumps(crop_metadata(crop, options), indent=2), encoding="utf-8"
        )

    return crop
