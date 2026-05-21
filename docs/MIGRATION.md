# Migration from inlined scripts

If you previously used `hardened_face_crop.py` / `validate_face_crops.py` / `batch_face_crops.py` in **christopherneilson.github.io** (or a copy), migrate to this package.

## 1. Install the package

```bash
pip install -r scripts/requirements-portrait.txt
```

Contents:

```text
portrait-crop[bg] @ git+https://github.com/christopherneilson/portrait-crop.git@v0.1.0
```

For local development before GitHub push:

```bash
pip install -e "../portrait-crop[bg]"
```

## 2. Replace single-image commands

| Before | After |
|--------|-------|
| `python scripts/hardened_face_crop.py --input … --output …` | `portrait-crop --input … --output … --preset balanced` |
| `python scripts/validate_face_crops.py crops/*.png` | `portrait-validate crops/*.png` |

Flags map 1:1 (`--debug-overlay`, `--metadata`, `--preset`, etc.).

## 3. Replace batch workflow

| Before | After |
|--------|-------|
| `python scripts/batch_face_crops.py --apply` | `python scripts/batch_coauthor_portraits.py --apply` |

The new adapter is thin and imports `portrait_crop` instead of local modules.

Optional: generate a YAML manifest and use generic batch:

```bash
portrait-batch --manifest scripts/portrait-jobs.yaml --validate --report reports/batch.csv
```

## 4. Deprecate old scripts

Old files remain with deprecation headers for one release cycle. Do not add new features there.

| Script | Status |
|--------|--------|
| `hardened_face_crop.py` | Deprecated → `portrait-crop` |
| `validate_face_crops.py` | Deprecated → `portrait-validate` |
| `batch_face_crops.py` | Deprecated → `batch_coauthor_portraits.py` |
| `crop_coauthor_faces.py` | Obsolete heuristic crop — do not use |

## 5. Verify existing outputs

After installing the package:

```bash
portrait-validate --glob "people-crops/*-balanced.png" --root images/team --fail-on-error
```

Or:

```bash
python -m portrait_crop.cli.validate --glob "people-crops/*-balanced.png" --root images/team
```

Re-crop only if validation fails or you change presets.

## 6. CI updates

```yaml
- run: pip install -r scripts/requirements-portrait.txt
- run: portrait-validate --glob "people-crops/*-balanced.png" --root images/team --fail-on-error
```

## Behavioral notes

- Validation `center_y_max` is **0.525** everywhere (aligned in package).
- Website `validate_face_crops.py` may have had extra `check_floating` — not in core package v0.1.0.
- Latest website `hardened_face_crop.py` logic (headroom lock, content-top refine) is ported into `portrait_crop.process`.

## Consumer repo checklist

- [ ] `requirements-portrait.txt` added and pinned to tag
- [ ] `batch_coauthor_portraits.py` (or custom manifest) in place
- [ ] Old scripts marked deprecated or removed
- [ ] CI validates crops with `portrait-validate`
- [ ] Team docs link to https://github.com/christopherneilson/portrait-crop
