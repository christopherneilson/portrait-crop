# Troubleshooting

## Install and environment

### `portrait-crop` command not found

Scripts may not be on `PATH` (common on Windows). Use:

```bash
python -m portrait_crop.cli.crop --help
```

Or reinstall with `pip install --user` and ensure Scripts directory is on `PATH`.

### `ImportError: rembg`

Background removal requires the optional extra:

```bash
pip install "portrait-crop[bg] @ git+https://github.com/christopherneilson/portrait-crop.git@v0.1.0"
```

Or set `background: keep` in manifest / `--background keep`.

### OpenCV permission error on Windows

If `pip install` fails updating `cv2.pyd`, close Python processes or use a venv:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev,bg]"
```

---

## Crop quality

### Head cut off at top

1. Use preset **`loose`** or increase margins via custom `CropOptions`.
2. Check `--debug-overlay` — red crop box should sit above the forehead line.
3. Source may be already cropped tight; prefer a higher-resolution original.

### Face too high / low in card

- Validation band: 0.42–0.525 center Y. See [VALIDATION.md](VALIDATION.md).
- Post-refine should fix most rembg drift; if not, try `--target-face-center-y 0.47`.
- Re-run with `--metadata` and inspect `geometry.detector`.

### `detector=fallback` on output

No Haar face found in source or output. Fixes:

- Use a clearer frontal photo
- Install `[landmarks]` + LBF model (see [DEVELOPMENT.md](DEVELOPMENT.md))
- Manual review (`fallback_detection` in catalog)

### Floating bust / gap below subject

The website repo has an extra `check_floating_portraits` helper; portrait-crop v0.1.0 does not include floating checks in core validate. Options:

- Tighten source crop manually
- Use consumer-site floating check if integrated

### Different output on two machines

Expected causes:

- Different **`rembg`** model weights
- Different OpenCV builds
- Pin git tag in `requirements.txt` and same Python version

---

## Batch failures

### `validation failed: face_too_high`

Output did not land in QA band. Do not update site markdown until fixed.

```bash
portrait-crop --input <source> --output <out> --preset loose --debug-overlay debug.jpg
portrait-validate <out>
```

### `rembg not installed`

Install `[bg]` or set manifest `background: keep`.

### `input missing`

Manifest paths are relative to manifest directory (or `--base-dir`). Use absolute paths if needed.

---

## Validation surprises

### Image passes but looks wrong

`fallback` detector skips vertical QA — check catalog category and tags.

### Image fails but looks fine

Haar forehead estimate may disagree with visual hairline. Inspect metrics:

```bash
portrait-validate image.png
# note y= and top= values
```

Adjust `--center-y-min` / `--max` only for site-wide policy (document the change).

---

## Git install

### `pip install git+https://…` fails

Repo must be **pushed** to GitHub with tag `v0.1.0`. Until then:

```bash
pip install -e "C:/path/to/portrait-crop[bg]"
```

---

## Getting help

1. `--debug-overlay` + `--metadata` on failing input
2. `portrait-catalog` for batch overview
3. Open an issue with detector, preset, validation metrics, and debug overlay (no private photos without consent)
