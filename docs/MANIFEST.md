# Batch manifest format

`portrait-batch` reads YAML manifests. Paths are relative to the manifest file’s directory unless you pass `--base-dir`.

## Minimal example

```yaml
defaults:
  preset: balanced
  background: remove
  validate: true
jobs:
  - id: jane-doe
    input: raw/jane-doe.jpg
    output: crops/jane-doe-balanced.png
```

## Full schema

### Top-level

| Key | Type | Required | Description |
|-----|------|----------|-------------|
| `defaults` | object | no | Defaults for all jobs |
| `jobs` | list | yes | List of job objects |

### `defaults` object

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `preset` | string | `balanced` | `tight`, `balanced`, `loose`, `thumbnail` |
| `background` | string | — | `remove` or `keep` |
| `output_size` | int | — | Override preset output size |
| `adjustment_level` | string | — | `none`, `light`, `medium`, `strong` |
| `output_format` | string | — | `png`, `webp`, `jpg` |
| `validate` | bool | `true` | Run `validate_one` after each job |
| `skip_existing` | bool | `false` | Skip if output file exists |

### Each `jobs[]` entry

| Key | Type | Required | Description |
|-----|------|----------|-------------|
| `id` | string | yes | Job identifier (used in reports and debug filenames) |
| `input` | string | yes | Source image path |
| `output` | string | yes | Output image path |
| `preset` | string | no | Override defaults preset |
| `source` | string | no | Original source (for catalog `non_square_source` tags) |
| `debug_overlay` | string | no | Per-job debug image path |
| `metadata` | string | no | Per-job JSON metadata path (default: `{output}.json` if omitted in code — currently written alongside output when processing) |

## Example: coauthor-style batch

```yaml
defaults:
  preset: balanced
  background: remove
  validate: true
  skip_existing: false
jobs:
  - id: marco-nieddu
    input: images/team/marco-nieddu-from-site.jpg
    output: images/team/people-crops/marco-nieddu-balanced.png
    source: images/team/marco-nieddu-from-site.jpg
  - id: juan-eberhard
    input: images/team/juan-eberhard.jpg
    output: images/team/people-crops/juan-eberhard-balanced.png
    source: images/team/juan-eberhard.jpg
```

```bash
portrait-batch --manifest scripts/portrait-jobs.yaml --base-dir /path/to/site --report reports/batch.csv
```

## Directory mode (no manifest)

```bash
portrait-batch --input-dir raw/ --output-dir crops/ --preset balanced
```

Creates one job per file in `input_dir`; outputs named `{stem}-balanced.png` in `output_dir`.

## Batch report

With `--report path.csv`:

- `path.csv` — CSV: `id,status,detail,issues`
- `path.json` — JSON array of `{id, ok, detail, issues}`

## Programmatic loading

```python
from pathlib import Path
from portrait_crop.batch import load_manifest, run_batch

defaults, jobs = load_manifest(Path("jobs.yaml"))
results = run_batch(jobs, defaults, dry_run=True)
```

See [examples/portrait-jobs.yaml](../examples/portrait-jobs.yaml).
