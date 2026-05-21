# Documentation index

| Document | What it covers |
|----------|----------------|
| [PIPELINE.md](PIPELINE.md) | Four-stage processing flow (detect → crop → post → QA) |
| [PRESETS.md](PRESETS.md) | `tight`, `balanced`, `loose`, `thumbnail` framing |
| [CLI.md](CLI.md) | All command-line tools and flags |
| [API.md](API.md) | Python library reference |
| [VALIDATION.md](VALIDATION.md) | QA rules, thresholds, and detector behavior |
| [MANIFEST.md](MANIFEST.md) | Batch job YAML format |
| [CATALOG.md](CATALOG.md) | Portrait categories, tags, and JSON schema |
| [INTEGRATION.md](INTEGRATION.md) | Installing in other repos, adapters, CI |
| [MIGRATION.md](MIGRATION.md) | Moving from inlined `hardened_face_crop.py` scripts |
| [TROUBLESHOOTING.md](TROUBLESHOOTING.md) | Common failures and fixes |
| [DEVELOPMENT.md](DEVELOPMENT.md) | Local setup, tests, releases |

## Quick paths

**First crop:** [README](../README.md) → `portrait-crop --input … --output …`

**Batch many images:** [MANIFEST.md](MANIFEST.md) → `portrait-batch --manifest …`

**Jekyll coauthor site:** [INTEGRATION.md](INTEGRATION.md) + [MIGRATION.md](MIGRATION.md)

**Something looks wrong:** [TROUBLESHOOTING.md](TROUBLESHOOTING.md) + `--debug-overlay`
