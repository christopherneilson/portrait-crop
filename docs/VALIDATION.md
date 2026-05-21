# Validation rules

`validate_one()` and `portrait-validate` enforce consistent framing on **output** square portraits. Rules apply after the full pipeline (including `rembg` and refine steps).

## Default thresholds

| Check | Default | CLI flag |
|-------|---------|----------|
| Face center Y (min) | `0.42` | `--center-y-min` |
| Face center Y (max) | `0.525` | `--center-y-max` |
| Top margin (min) | `0.08` | `--min-top-margin` |

**Face center Y** = midpoint between estimated forehead and chin, divided by image height (0 = top of frame, 1 = bottom).

**Top margin** = estimated forehead Y / image height.

## Detector-specific behavior

### `haar` and `landmarks` (trusted)

All vertical checks run:

- `face_center_y` must be in `[center_y_min, center_y_max]`
- `top_margin` must be ≥ `min_top_margin`, unless **headroom locked**
- **Head cutoff:** `forehead_y < 2%` of height AND `geo.top < 1.5%` of height

### `fallback` (not trusted)

The fallback detector uses a **fixed prior**, not a measured face. Vertical center checks are **skipped** because they would false-fail.

Still checked:

- Alpha/brightness headroom: if top opaque rows start above 3% of height → `possible_head_cutoff`

Category: portraits with only fallback detection are labeled `fallback_detection` in catalogs (see [CATALOG.md](CATALOG.md)).

### `none` / unreadable

File cannot be opened → `unreadable`, `ok=False`.

## Headroom locked

When `top_margin < 0.02` (subject flush to top edge), the effective minimum top margin becomes **0**. This matches post-refine behavior for portraits that already use the full frame height.

## Haar forehead adjustment

For validation metrics on outputs, Haar (and fallback) use:

```
forehead_y = geo.forehead_y - 0.14 * face_h
```

Landmarks use raw `geo.forehead_y`.

## Post-refine vs validate bands

| Stage | Center Y band | Min top margin |
|-------|---------------|----------------|
| `refine_output_framing` | 0.44 – 0.525 | 0.09 (0.05 if headroom locked) |
| `validate_one` | 0.42 – 0.525 | 0.08 (0 if headroom locked) |

Refine is slightly stricter on the low end to fix drift before QA.

## Issue strings

| Issue | Meaning |
|-------|---------|
| `face_too_high` | Center Y below minimum |
| `face_too_low` | Center Y above maximum |
| `low_top_margin` | Not enough space above forehead |
| `possible_head_cutoff` | Forehead near or past top edge |
| `unreadable` | File missing or corrupt |

## When validation passes but looks wrong

1. Run `portrait-crop` with `--debug-overlay` on the **source** image.
2. Check `detector` in metadata JSON — if `fallback`, re-shoot or use a clearer source.
3. Try preset `loose` for more headroom.
4. Set `--background keep` to isolate crop vs rembg issues.

See [TROUBLESHOOTING.md](TROUBLESHOOTING.md).
