# Examples

## `portrait-jobs.yaml`

Sample batch manifest for `portrait-batch`:

```bash
# From repo root
portrait-batch --manifest examples/portrait-jobs.yaml --dry-run
```

Copy and edit paths for your project:

```yaml
defaults:
  preset: balanced
  background: remove
  validate: true
jobs:
  - id: your-person-id
    input: raw/photo.jpg
    output: crops/your-person-balanced.png
    source: raw/photo.jpg
```

## Single image (shell)

```bash
portrait-crop \
  --input /path/to/source.jpg \
  --output /path/to/out-balanced.png \
  --preset balanced \
  --debug-overlay /path/to/debug.jpg \
  --metadata /path/to/out-balanced.json

portrait-validate /path/to/out-balanced.png
portrait-catalog /path/to/out-balanced.png --out /tmp/catalog.json
```

## Python script

```python
from pathlib import Path
from portrait_crop import PRESETS, process_image, validate_one, classify_portrait

src = Path("raw/jane.jpg")
out = Path("crops/jane-balanced.png")

process_image(src, out, PRESETS["balanced"])
assert validate_one(out).ok
print(classify_portrait(out, source_path=src).category)
```

## Coauthor site (Jekyll)

See consumer repo `scripts/batch_coauthor_portraits.py` and [docs/INTEGRATION.md](../docs/INTEGRATION.md).
