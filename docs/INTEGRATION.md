# Integrating portrait-crop in other repos

See also: [CLI.md](CLI.md), [MANIFEST.md](MANIFEST.md), [MIGRATION.md](MIGRATION.md), [TROUBLESHOOTING.md](TROUBLESHOOTING.md).

## Install from GitHub

Add to `requirements.txt`:

```text
portrait-crop[bg] @ git+https://github.com/christopherneilson/portrait-crop.git@v0.1.0
```

Or `pyproject.toml`:

```toml
[project]
dependencies = [
  "portrait-crop[bg] @ git+https://github.com/christopherneilson/portrait-crop.git@v0.1.0",
]
```

Upgrade by changing the tag (`v0.1.1`, etc.) and reinstalling.

## Single image (CLI)

```bash
portrait-crop --input assets/team/raw/jane.jpg --output assets/team/crops/jane-balanced.png --preset balanced
portrait-validate assets/team/crops/jane-balanced.png --fail-on-error
```

## Batch via manifest

Check a manifest into your repo (paths relative to manifest file):

```yaml
# scripts/portrait-jobs.yaml
defaults:
  preset: balanced
  background: remove
  validate: true
jobs:
  - id: jane-doe
    input: images/team/jane-doe.jpg
    output: images/team/people-crops/jane-doe-balanced.png
    source: images/team/jane-doe.jpg
```

```bash
portrait-batch --manifest scripts/portrait-jobs.yaml --base-dir . --report reports/portrait-batch.csv
portrait-catalog --manifest scripts/portrait-jobs.yaml --glob "people-crops/*-balanced.png" --root images/team --out catalog.json
```

## Programmatic use

```python
from pathlib import Path
from portrait_crop import PRESETS, process_image, validate_one, classify_portrait

opts = PRESETS["balanced"]
process_image(Path("in.jpg"), Path("out.png"), opts)
assert validate_one(Path("out.png")).ok
```

## Site-specific adapter (Jekyll coauthors example)

Keep thin scripts in the consumer repo that:

1. Scan site-specific markdown (`_coauthors/*.md`)
2. Resolve source image paths
3. Build a manifest or call `run_batch` directly
4. Update front matter **only** when `validate_one` passes

See `christopherneilson.github.io/scripts/batch_coauthor_portraits.py` for the reference adapter.

## CI recommendation

```yaml
- run: pip install "portrait-crop[bg] @ git+https://github.com/christopherneilson/portrait-crop.git@v0.1.0"
- run: portrait-validate --glob "people-crops/*-balanced.png" --root images/team --fail-on-error
```

## Optional: editable local install during development

```bash
git clone https://github.com/christopherneilson/portrait-crop.git
cd portrait-crop
pip install -e ".[dev,bg]"
```

Consumer repo:

```text
-e ../portrait-crop[bg]
```

## What stays in the consumer repo

- Raw source photos
- Cropped outputs and git paths in content
- Site-specific batch adapters and manifest generators
- OpenAI/generative portrait tools (out of scope for portrait-crop)
