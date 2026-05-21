# CLI reference

All commands are installed with the package (`pip install portrait-crop[bg]`). On Windows, if scripts are not on `PATH`, use:

```bash
python -m portrait_crop.cli.crop --help
python -m portrait_crop.cli.validate --help
python -m portrait_crop.cli.batch --help
python -m portrait_crop.cli.catalog --help
```

---

## `portrait-crop`

Process a single image into a square portrait.

```bash
portrait-crop \
  --input path/to/source.jpg \
  --output path/to/out-balanced.png \
  --preset balanced \
  --debug-overlay path/to/debug.jpg \
  --metadata path/to/out.json
```

| Flag | Default | Description |
|------|---------|-------------|
| `--input` | *(required)* | Source image path |
| `--output` | *(required)* | Output image path |
| `--preset` | `balanced` | `tight`, `balanced`, `loose`, `thumbnail` |
| `--output-size` | from preset | Square output side in pixels |
| `--target-face-center-y` | from preset | Face center in output (0=top, 1=bottom) |
| `--background` | from preset | `remove` (needs `[bg]`) or `keep` |
| `--adjustment-level` | `light` | `none`, `light`, `medium`, `strong` |
| `--format` | `png` | `png`, `webp`, `jpg` |
| `--quality` | `90` | JPEG/WebP quality |
| `--debug-overlay` | — | Save source image with face box + crop square |
| `--metadata` | — | Write JSON crop geometry and options |

**Exit:** 0 on success; raises on read/process errors.

---

## `portrait-validate`

QA one or more output images.

```bash
portrait-validate crops/*.png
portrait-validate --glob "people-crops/*-balanced.png" --root images/team --fail-on-error
portrait-validate --glob "**/*.png" --root . --report report.json
```

| Flag | Default | Description |
|------|---------|-------------|
| `paths` | — | Positional image paths |
| `--glob` | — | Glob pattern under `--root` |
| `--root` | `.` | Base directory for glob |
| `--center-y-min` | `0.42` | Minimum face center Y ratio |
| `--center-y-max` | `0.525` | Maximum face center Y ratio |
| `--min-top-margin` | `0.08` | Minimum forehead-to-top margin ratio |
| `--report` | — | Write JSON array of results |
| `--fail-on-error` | off | Exit code 1 if any image fails |

**Exit:** 0 if all pass (or no `--fail-on-error`); 1 if any fail with `--fail-on-error`; 2 if no paths.

---

## `portrait-batch`

Run many crops from a YAML manifest or a directory pair.

```bash
portrait-batch --manifest portrait-jobs.yaml --report batch-report.csv
portrait-batch --manifest jobs.yaml --dry-run
portrait-batch --input-dir raw/ --output-dir crops/ --preset balanced
```

| Flag | Default | Description |
|------|---------|-------------|
| `--manifest` | — | YAML job file (see [MANIFEST.md](MANIFEST.md)) |
| `--base-dir` | manifest dir | Resolve relative paths in manifest |
| `--input-dir` | — | With `--output-dir`: batch all files in folder |
| `--output-dir` | — | Output folder for directory mode |
| `--preset` | `balanced` | Default preset when not set per job |
| `--background` | — | Override default `remove` / `keep` |
| `--dry-run` | off | Print jobs without processing |
| `--validate` / `--no-validate` | validate on | Fail job if validation fails |
| `--skip-existing` | off | Skip jobs whose output already exists |
| `--debug-overlay-dir` | — | Write `{id}-debug.jpg` per job |
| `--report` | — | Write CSV + `.json` batch summary |
| `--fail-fast` | off | Stop on first failure |

**Exit:** 0 if all jobs ok; 1 if any failed (unless `--dry-run`).

---

## `portrait-catalog`

Classify outputs and build a catalog file.

```bash
portrait-catalog crops/*.png --out catalog.json
portrait-catalog --glob "*-balanced.png" --root images/team --out catalog.json --csv catalog.csv
portrait-catalog --manifest portrait-jobs.yaml --glob "*-balanced.png" --root images/team --out catalog.json
```

| Flag | Default | Description |
|------|---------|-------------|
| `paths` | — | Positional image paths |
| `--glob` | — | Glob under `--root` |
| `--root` | `.` | Base for glob |
| `--out` | `catalog.json` | Output JSON catalog |
| `--csv` | — | Optional CSV export |
| `--manifest` | — | YAML manifest to attach `source` paths per output |

See [CATALOG.md](CATALOG.md) for output schema.

---

## Typical workflows

### One-off portrait

```bash
portrait-crop --input raw.jpg --output crop.png --preset balanced --debug-overlay debug.jpg
portrait-validate crop.png --fail-on-error
```

### Full batch with report

```bash
portrait-batch --manifest jobs.yaml --validate --report reports/batch.csv
portrait-catalog --manifest jobs.yaml --glob "crops/*-balanced.png" --root . --out reports/catalog.json
```

### CI gate

```bash
portrait-validate --glob "crops/*-balanced.png" --root assets --fail-on-error
```
