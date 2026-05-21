# Catalog and categorization

`classify_portrait()` and `portrait-catalog` assign each output a **primary category** and optional **tags** for dashboards, CI summaries, and manual review queues.

## Primary categories

| Category | Meaning | Typical action |
|----------|---------|----------------|
| `ready` | Passed validation | Safe to publish / reference in site |
| `validation_failed` | Trusted detector but failed QA | Re-crop, tune preset, or fix source |
| `fallback_detection` | Detector was `fallback` | Manual review recommended |
| `unreadable` | File missing or corrupt | Fix path or re-export |

### Category precedence

1. `unreadable` — if file cannot be read
2. `fallback_detection` — if `detector == "fallback"` (even if validation passed)
3. `validation_failed` — if trusted detector and `ok=False`
4. `ready` — otherwise

## Tags

Tags are multi-valued strings on each `PortraitReport`.

| Tag | When added |
|-----|------------|
| `detector:haar` | Haar detection used in validation |
| `detector:landmarks` | Landmark detection |
| `detector:fallback` | Fallback prior |
| `face_too_high` | Center Y below band |
| `face_too_low` | Center Y above band |
| `low_top_margin` | Insufficient forehead margin |
| `possible_head_cutoff` | Head near top edge |
| `transparent_png` | Output has alpha / transparency |
| `non_square_source` | Source image width ≠ height |
| `source_unreadable` | Source path missing or corrupt |
| `passed_despite_fallback` | Fallback detector but validation ok |

## JSON catalog schema

Written by `write_catalog_json()` / `portrait-catalog --out`:

```json
{
  "count": 43,
  "by_category": {
    "ready": 40,
    "fallback_detection": 2,
    "validation_failed": 1,
    "unreadable": 0
  },
  "portraits": [
    {
      "path": "crops/jane-balanced.png",
      "category": "ready",
      "tags": ["detector:haar", "transparent_png"],
      "validation": {
        "path": "crops/jane-balanced.png",
        "ok": true,
        "width": 700,
        "height": 700,
        "face_center_y_ratio": 0.47,
        "top_margin_ratio": 0.12,
        "detector": "haar",
        "issues": []
      },
      "source_path": "raw/jane.jpg"
    }
  ]
}
```

## CSV export

`portrait-catalog --csv catalog.csv` columns:

| Column | Description |
|--------|-------------|
| `path` | Output path |
| `category` | Primary category |
| `tags` | Semicolon-separated tags |
| `detector` | From validation |
| `face_center_y` | Ratio |
| `top_margin` | Ratio |
| `ok` | Validation boolean |

## Usage

```bash
# Scan all balanced crops
portrait-catalog \
  --glob "people-crops/*-balanced.png" \
  --root images/team \
  --out reports/catalog.json \
  --csv reports/catalog.csv

# Attach sources from manifest
portrait-catalog \
  --manifest portrait-jobs.yaml \
  --glob "crops/*-balanced.png" \
  --root . \
  --out catalog.json
```

```python
from pathlib import Path
from portrait_crop import build_catalog, write_catalog_json

paths = list(Path("crops").glob("*-balanced.png"))
reports = build_catalog(paths)
write_catalog_json(reports, Path("catalog.json"))
```

## Filtering for review

| Filter | Command idea |
|--------|----------------|
| Needs review | `category != ready` |
| Fallback only | `category == fallback_detection` |
| Head issues | tags contain `possible_head_cutoff` |

Parse JSON in CI and fail if `validation_failed` or `unreadable` count > 0.
