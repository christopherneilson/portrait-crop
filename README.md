# portrait-crop

Deterministic, **identity-preserving** square portrait crops for profile images. Detects faces (Haar cascades by default; optional LBF landmarks), computes a safe crop with explicit head/chin margins, optionally removes the background, and refines framing so faces land in a consistent vertical band.

Non-generative: no face synthesis, only crop + optional `rembg` segmentation + mild PIL adjustments.

## Install

```bash
pip install "portrait-crop @ git+https://github.com/christopherneilson/portrait-crop.git@v0.1.0"
```

With background removal (recommended for profile cards):

```bash
pip install "portrait-crop[bg] @ git+https://github.com/christopherneilson/portrait-crop.git@v0.1.0"
```

Optional landmark detector (requires OpenCV contrib + `lbfmodel.yaml`):

```bash
pip install "portrait-crop[landmarks] @ git+https://github.com/christopherneilson/portrait-crop.git@v0.1.0"
```

Pin a **git tag** (not floating `main`) so outputs stay reproducible across machines.

## Quick start

```bash
portrait-crop \
  --input photo.jpg \
  --output portrait-balanced.png \
  --preset balanced \
  --debug-overlay debug.jpg

portrait-validate portrait-balanced.png
portrait-catalog --glob "**/*-balanced.png" --root ./images --out catalog.json
```

## Presets

| Preset | Output size | Target face center Y | Top / side / bottom margins (× face h/w) |
|--------|-------------|----------------------|------------------------------------------|
| `tight` | 420 | 0.46 | 0.42 / 0.28 / 0.32 |
| `balanced` | 700 | 0.48 | 0.58 / 0.38 / 0.50 |
| `loose` | 700 | 0.48 | 0.75 / 0.50 / 0.70 |
| `thumbnail` | 420 | 0.46 | 0.48 / 0.30 / 0.38 |

See [docs/PRESETS.md](docs/PRESETS.md) for details.

## CLI commands

| Command | Description |
|---------|-------------|
| `portrait-crop` | Process one image |
| `portrait-validate` | QA outputs (center band, top margin, head cutoff) |
| `portrait-batch` | Batch from YAML manifest or input/output directories |
| `portrait-catalog` | Classify outputs into `ready` / `validation_failed` / `fallback_detection` / `unreadable` |

### Batch manifest example

```yaml
defaults:
  preset: balanced
  background: remove
  validate: true
jobs:
  - id: jane-doe
    input: raw/jane.jpg
    output: crops/jane-balanced.png
    source: raw/jane.jpg
```

```bash
portrait-batch --manifest portrait-jobs.yaml --report batch-report.csv
```

## Python API

```python
from pathlib import Path
from portrait_crop import PRESETS, process_image, validate_one, classify_portrait, run_batch, load_manifest

opts = PRESETS["balanced"]
crop = process_image(Path("in.jpg"), Path("out.png"), opts)
result = validate_one(Path("out.png"))
report = classify_portrait(Path("out.png"), source_path=Path("in.jpg"))
```

## Catalog schema

`portrait-catalog` writes JSON:

```json
{
  "count": 10,
  "by_category": { "ready": 8, "fallback_detection": 2 },
  "portraits": [
    {
      "path": "crops/jane-balanced.png",
      "category": "ready",
      "tags": ["detector:haar"],
      "validation": { "ok": true, "face_center_y_ratio": 0.47 }
    }
  ]
}
```

## Validation defaults

- Face vertical center: **0.42 – 0.525** of frame height
- Minimum top margin: **0.08** (relaxed when headroom is locked at top edge)
- **`fallback` detector**: vertical center checks are skipped (fixed prior, not measured face); alpha headroom check still runs

## Limitations

- **`rembg`** model/version can change output bytes slightly between installs
- **Haar** is the typical production path; landmarks need contrib + model file
- Does not perform generative retouching or identity changes

## Documentation

Full index: **[docs/README.md](docs/README.md)**

| Guide | Topic |
|-------|--------|
| [PIPELINE.md](docs/PIPELINE.md) | Detect → crop → post-process → validate |
| [CLI.md](docs/CLI.md) | All commands and flags |
| [API.md](docs/API.md) | Python library reference |
| [PRESETS.md](docs/PRESETS.md) | Framing presets |
| [VALIDATION.md](docs/VALIDATION.md) | QA thresholds and detector rules |
| [MANIFEST.md](docs/MANIFEST.md) | Batch YAML format |
| [CATALOG.md](docs/CATALOG.md) | Categories, tags, JSON schema |
| [INTEGRATION.md](docs/INTEGRATION.md) | Other repos and CI |
| [MIGRATION.md](docs/MIGRATION.md) | From inlined website scripts |
| [TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) | Common issues |
| [DEVELOPMENT.md](docs/DEVELOPMENT.md) | Tests, releases, contributing |

## Related approaches (not in this package)

- Alpha-only bottom anchoring (no face detect) — see consumer-site `clean_center_portraits` patterns
- Generative portrait cleanup — out of scope

## License

MIT
