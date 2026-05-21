# Python API reference

```python
from pathlib import Path
from portrait_crop import (
    PRESETS,
    CropOptions,
    CropResult,
    FaceGeometry,
    MarginProfile,
    PortraitReport,
    ValidationResult,
    BatchJob,
    BatchResult,
    build_catalog,
    classify_portrait,
    load_manifest,
    process_image,
    resolve_options,
    run_batch,
    validate_one,
)
```

Install: `pip install "portrait-crop[bg] @ git+https://github.com/…/portrait-crop.git@v0.1.0"`

---

## Core processing

### `process_image(input_path, output_path, options, debug_overlay_path=None, metadata_path=None) -> CropResult`

Run the full pipeline on one file.

```python
from pathlib import Path
from portrait_crop import PRESETS, process_image

opts = PRESETS["balanced"]
crop = process_image(
    Path("raw/jane.jpg"),
    Path("crops/jane-balanced.png"),
    opts,
    debug_overlay_path=Path("debug/jane.jpg"),
    metadata_path=Path("crops/jane-balanced.json"),
)
print(crop.geometry.detector, crop.side)
```

**Raises:** `RuntimeError` if input unreadable; `ImportError` if `background="remove"` without `rembg`.

### `resolve_options(preset="balanced", **overrides) -> CropOptions`

Build options from a preset name.

```python
from portrait_crop import resolve_options

opts = resolve_options(
    "balanced",
    output_size=512,
    background="keep",
    adjustment_level="none",
)
```

| Override | Type | Description |
|----------|------|-------------|
| `output_size` | `int` | Square output pixels |
| `target_face_center_y` | `float` | 0–1 vertical face center target |
| `background` | `"remove"` \| `"keep"` | Background handling |
| `adjustment_level` | str | `none`, `light`, `medium`, `strong` |
| `output_format` | str | `png`, `webp`, `jpg` |
| `quality` | `int` | JPEG/WebP quality |

### `PRESETS: dict[str, CropOptions]`

Frozen preset configurations. Keys: `tight`, `balanced`, `loose`, `thumbnail`.

---

## Detection and crop (low-level)

### `detect_face_geometry(image_bgr) -> FaceGeometry`

Run detector chain on a BGR `numpy` array (OpenCV format).

```python
import cv2
from portrait_crop.detect import detect_face_geometry

bgr = cv2.imread("photo.jpg")
geo = detect_face_geometry(bgr)
```

### `compute_safe_square_crop(geo, img_w, img_h, margin, target_face_center_y) -> CropResult`

Compute crop box without writing files. Import from `portrait_crop.crop`.

---

## Validation

### `validate_one(path, center_y_min=0.42, center_y_max=0.525, min_top_margin=0.08) -> ValidationResult`

Returns `ValidationResult` with fields:

| Field | Type | Description |
|-------|------|-------------|
| `path` | `str` | Image path |
| `ok` | `bool` | All checks passed |
| `width`, `height` | `int` | Image dimensions |
| `face_center_y_ratio` | `float` \| `None` | Face center / height |
| `top_margin_ratio` | `float` \| `None` | Forehead to top / height |
| `detector` | `str` | `haar`, `landmarks`, `fallback`, `none` |
| `issues` | `list[str]` | Human-readable failure reasons |

See [VALIDATION.md](VALIDATION.md) for rule details.

---

## Categorization

### `classify_portrait(path, source_path=None, **validate_kwargs) -> PortraitReport`

Assign primary category and tags. See [CATALOG.md](CATALOG.md).

```python
report = classify_portrait(
    Path("crops/jane-balanced.png"),
    source_path=Path("raw/jane.jpg"),
)
print(report.category, report.tags)
```

### `build_catalog(paths, sources=None, **validate_kwargs) -> list[PortraitReport]`

Classify many paths. `sources` maps output path (or basename) to source `Path`.

### `write_catalog_json(reports, out_path)` / `write_catalog_csv(reports, out_path)`

Serialize catalog results.

---

## Batch

### `load_manifest(manifest_path, base_dir=None) -> tuple[BatchDefaults, list[BatchJob]]`

Parse YAML manifest. See [MANIFEST.md](MANIFEST.md).

### `run_batch(jobs, defaults=None, *, dry_run=False, debug_overlay_dir=None, fail_fast=False) -> list[BatchResult]`

Execute jobs. Each `BatchResult` has `job_id`, `ok`, `detail`, `validation_issues`.

```python
from pathlib import Path
from portrait_crop.batch import load_manifest, run_batch, write_batch_report

defaults, jobs = load_manifest(Path("jobs.yaml"))
results = run_batch(jobs, defaults, dry_run=False)
write_batch_report(results, Path("report.csv"))
```

### `jobs_from_directory(input_dir, output_dir, pattern="*", suffix="-balanced.png") -> list[BatchJob]`

Build jobs from all files in a folder.

---

## Types

| Class | Module | Purpose |
|-------|--------|---------|
| `MarginProfile` | `types` | Top/side/bottom margin fractions |
| `CropOptions` | `types` | Full processing options |
| `FaceGeometry` | `types` | Detected anchors |
| `CropResult` | `types` | Crop box + geometry |
| `ValidationResult` | `validate` | QA result |
| `PortraitReport` | `categorize` | Category + tags |
| `BatchJob` | `batch` | Single manifest job |
| `BatchDefaults` | `batch` | Manifest defaults |
| `BatchResult` | `batch` | Per-job outcome |

---

## Module layout

```
portrait_crop/
  detect.py      # detect_face_geometry
  crop.py        # compute_safe_square_crop
  process.py     # process_image, refine_output_framing
  validate.py    # validate_one
  categorize.py  # classify_portrait, build_catalog
  batch.py       # load_manifest, run_batch
  presets.py     # PRESETS
  options.py     # resolve_options
  debug.py       # draw_debug_overlay, crop_metadata
  cli/           # argparse entry points
```
