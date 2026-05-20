# Processing pipeline

Portrait-crop runs four deterministic stages. Stages 3–4 are required for consistent card thumbnails after background removal.

```mermaid
flowchart TD
  input[InputImage] --> detect[Stage1_Detect]
  detect --> safeCrop[Stage2_SafeSquareCrop]
  safeCrop --> post[Stage3_PostProcess]
  post --> qa[Stage4_ValidateCatalog]
```

## Stage 1 — Detection

Priority order in `detect_face_geometry()`:

1. **Landmarks** — OpenCV LBF (`opencv-contrib` + `lbfmodel.yaml` beside Haar data). Uses eye region indices 36–47 when available.
2. **Haar** — `frontalface_default`, `frontalface_alt2`, `profileface`. Best candidate by area minus distance-to-center penalty. Box extended upward 14% face height for hair, downward 6% for chin.
3. **Fallback** — Fixed prior centered at ~36% image height when no face is found.

### Anchors

| Field | Meaning |
|-------|---------|
| `eye_cx`, `eye_cy` | Horizontal centering target |
| `forehead_y` | Top of face (landmarks) or adjusted Haar top |
| `chin_y` | Bottom of face region |
| `detector` | `landmarks`, `haar`, or `fallback` |

## Stage 2 — Safe square crop

`compute_safe_square_crop()` builds the largest square that satisfies:

- **Top**: `effective_forehead - top_margin` never clipped (with hair pad: +10% Haar, +12% fallback, +5% landmarks)
- **Sides**: `eye_cx ± face_w/2 + side_margin`
- **Bottom**: `chin_y + bottom_margin`
- **Vertical placement**: face center at `target_face_center_y` (preset, e.g. 0.48 for `balanced`)

If the portrait is flush to the top edge, top margin is relaxed instead of demanding imaginary headroom above the file.

## Stage 3 — Post-process

On the cropped square (resized to `output_size`):

1. Optional **`rembg`** background removal (`background: remove`)
2. **`apply_adjustments`** — autocontrast + unsharp (`none` | `light` | `medium` | `strong`)
3. **`refine_output_framing`** — re-detect on output; shift/scale to land in QA band (fixes post-rembg drift)
4. **`finalize_portrait_framing`** — last-chance fixed shift if refine cannot reach band

Headroom-locked portraits (content starts within 5% of top) use relaxed top-margin rules to avoid over-shifting.

## Stage 4 — Validate and catalog

**`validate_one`** checks:

- Readable file
- Face center Y in [0.42, 0.525] when detector is trusted
- Top margin ≥ 0.08 (or 0 when headroom locked)
- Possible head cutoff heuristics

**`classify_portrait`** assigns:

| Category | When |
|----------|------|
| `ready` | Validation passed |
| `validation_failed` | Trusted detection but failed checks |
| `fallback_detection` | Detector was `fallback` |
| `unreadable` | Cannot open file |

Tags include `detector:*`, `face_too_high`, `low_top_margin`, `transparent_png`, `non_square_source`.

## Debug output

`--debug-overlay` draws on the **source** image:

- Green: detected face box
- Red: crop square
- Cyan: eye point
- Yellow: forehead and chin lines

`--metadata` writes JSON with crop box, geometry, and options.
