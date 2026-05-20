# Presets reference

All presets use `background: remove` and `adjustment_level: light` by default unless overridden via `resolve_options()`.

## Comparison table

| Preset | `output_size` | `target_face_center_y` | Top margin (× face h) | Side (× face w) | Bottom (× face h) | Min top px | Min side px |
|--------|---------------|------------------------|------------------------|-----------------|-------------------|------------|-------------|
| `tight` | 420 | 0.46 | 0.42 | 0.28 | 0.32 | 10 | 8 |
| `balanced` | 700 | 0.48 | 0.58 | 0.38 | 0.50 | 14 | 12 |
| `loose` | 700 | 0.48 | 0.75 | 0.50 | 0.70 | 18 | 16 |
| `thumbnail` | 420 | 0.46 | 0.48 | 0.30 | 0.38 | 10 | 8 |

## When to use each

- **`balanced`** — Default for author/coauthor profile cards (~700px, generous headroom).
- **`tight`** — Small avatars, dense grids (~420px).
- **`loose`** — Full-shoulder editorial framing when source resolution allows.
- **`thumbnail`** — Legacy alias similar to tight; slightly more headroom than `tight`.

## Overrides

```python
from portrait_crop import resolve_options

opts = resolve_options(
    "balanced",
    output_size=512,
    background="keep",
    adjustment_level="none",
    target_face_center_y=0.47,
)
```

## QA bands used after crop

Post-refine targets (on the **output** square):

- Face center Y: 0.44 – 0.525 (refine), validate 0.42 – 0.525
- Minimum top margin: 0.09 (refine), 0.08 (validate)
