"""portrait-catalog CLI."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from portrait_crop.categorize import build_catalog, write_catalog_csv, write_catalog_json


def main() -> None:
    parser = argparse.ArgumentParser(description="Classify portrait outputs into a catalog.")
    parser.add_argument("paths", nargs="*", help="Image paths.")
    parser.add_argument("--glob", default="", help="Glob under --root.")
    parser.add_argument("--root", default=".", help="Root for --glob.")
    parser.add_argument("--out", default="catalog.json", help="Output JSON path.")
    parser.add_argument("--csv", default="", help="Optional CSV output.")
    parser.add_argument("--manifest", default="", help="YAML manifest for source paths (job.source).")
    args = parser.parse_args()

    paths: list[Path] = [Path(p) for p in args.paths]
    if args.glob:
        paths.extend(sorted(Path(args.root).glob(args.glob)))

    if not paths:
        print("No paths provided.", file=sys.stderr)
        sys.exit(2)

    sources: dict[str, Path] = {}
    if args.manifest:
        import yaml

        raw = yaml.safe_load(Path(args.manifest).read_text(encoding="utf-8"))
        base = Path(args.manifest).parent
        for entry in raw.get("jobs") or []:
            out = base / entry["output"]
            src = base / entry["source"] if entry.get("source") else None
            if src:
                sources[str(out)] = src
                sources[out.name] = src

    reports = build_catalog(paths, sources)
    write_catalog_json(reports, Path(args.out))
    print(f"Wrote catalog ({len(reports)} portraits) to {args.out}")
    for cat in ("ready", "validation_failed", "fallback_detection", "unreadable"):
        n = sum(1 for r in reports if r.category == cat)
        if n:
            print(f"  {cat}: {n}")

    if args.csv:
        write_catalog_csv(reports, Path(args.csv))
        print(f"Wrote CSV to {args.csv}")


if __name__ == "__main__":
    main()
