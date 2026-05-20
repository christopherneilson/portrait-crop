"""portrait-batch CLI."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from portrait_crop.batch import (
    BatchDefaults,
    jobs_from_directory,
    load_manifest,
    run_batch,
    write_batch_report,
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Batch portrait crops from manifest or directory.")
    parser.add_argument("--manifest", default="", help="YAML/JSON job manifest.")
    parser.add_argument("--input-dir", default="", help="Input directory (with --output-dir).")
    parser.add_argument("--output-dir", default="", help="Output directory.")
    parser.add_argument("--preset", default="balanced")
    parser.add_argument("--background", choices=["remove", "keep"], default=None)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--validate", action="store_true", default=True)
    parser.add_argument("--no-validate", action="store_false", dest="validate")
    parser.add_argument("--skip-existing", action="store_true")
    parser.add_argument("--debug-overlay-dir", default="")
    parser.add_argument("--report", default="", help="CSV + JSON batch report.")
    parser.add_argument("--fail-fast", action="store_true")
    parser.add_argument("--base-dir", default="", help="Base path for manifest-relative paths.")
    args = parser.parse_args()

    defaults = BatchDefaults(
        preset=args.preset,
        background=args.background,
        validate=args.validate,
        skip_existing=args.skip_existing,
    )
    debug_dir = Path(args.debug_overlay_dir) if args.debug_overlay_dir else None

    if args.manifest:
        base = Path(args.base_dir) if args.base_dir else Path(args.manifest).parent
        defaults, jobs = load_manifest(Path(args.manifest), base)
        if args.background:
            defaults.background = args.background
        if args.skip_existing:
            defaults.skip_existing = True
    elif args.input_dir and args.output_dir:
        jobs = jobs_from_directory(Path(args.input_dir), Path(args.output_dir))
    else:
        print("Provide --manifest or both --input-dir and --output-dir.", file=sys.stderr)
        sys.exit(2)

    if not jobs:
        print("No jobs to run.", file=sys.stderr)
        sys.exit(2)

    results = run_batch(jobs, defaults, dry_run=args.dry_run, debug_overlay_dir=debug_dir, fail_fast=args.fail_fast)

    ok_n = sum(1 for r in results if r.ok)
    fail_n = len(results) - ok_n
    print(f"Batch done: {ok_n} ok, {fail_n} failed (of {len(results)})")
    for r in results:
        status = "OK" if r.ok else "FAIL"
        extra = f" | {', '.join(r.validation_issues)}" if r.validation_issues else ""
        print(f"  [{status}] {r.job_id}: {r.detail}{extra}")

    if args.report and not args.dry_run:
        write_batch_report(results, Path(args.report))

    if fail_n and not args.dry_run:
        sys.exit(1)


if __name__ == "__main__":
    main()
