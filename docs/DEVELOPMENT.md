# Development guide

## Repository setup

```bash
git clone https://github.com/christopherneilson/portrait-crop.git
cd portrait-crop
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -e ".[dev,bg]"
```

## Running tests

```bash
pytest -q
pytest tests/test_crop_invariants.py -v
```

Tests use synthetic images only; no coauthor photos in the repo.

## Running CLIs locally

```bash
portrait-crop --input path/to.jpg --output /tmp/out.png --preset balanced
portrait-validate /tmp/out.png
```

## Optional: landmark detector

```bash
pip install -e ".[landmarks]"
```

Download OpenCV LBF model and place at:

```
{opencv-data}/lbfmodel/lbfmodel.yaml
```

Typically beside Haar cascades (see `cv2.data.haarcascades` parent + `lbfmodel/`). Without it, Haar remains the production path.

## Project layout

| Path | Purpose |
|------|---------|
| `src/portrait_crop/` | Library code |
| `src/portrait_crop/cli/` | Console entry points |
| `tests/` | pytest suite |
| `docs/` | Documentation |
| `examples/` | Sample manifests |

## Adding a preset

1. Add entry to `src/portrait_crop/presets.py`
2. Document in `docs/PRESETS.md`
3. Add test if behavior is non-trivial

## Release checklist

1. Update `CHANGELOG.md` and `src/portrait_crop/__init__.py` `__version__`
2. Run `pytest`
3. Commit and tag: `git tag v0.1.1`
4. Push: `git push origin main --tags`
5. Consumer repos bump pin: `portrait-crop @ git+…@v0.1.1`

## CI

GitHub Actions (`.github/workflows/ci.yml`) runs tests on Python 3.10–3.12 with `pip install -e ".[dev]"` (no rembg in CI to keep runs fast; bg tests optional locally).

## Code style

- Keep pipeline **deterministic** and **non-generative**
- Prefer explicit margin math in `crop.py` over magic numbers without comment
- Public API changes require `docs/API.md` and `CHANGELOG.md` updates
