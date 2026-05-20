"""portrait-validate CLI."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

from portrait_crop.validate import (
    DEFAULT_CENTER_Y_MAX,
    DEFAULT_CENTER_Y_MIN,
    DEFAULT_MIN_TOP_MARGIN,
    validate_one,
)


def collect_paths(args: argparse.Namespace) -> list[Path]:
    paths: list[Path] = [Path(p) for p in args.paths]
    if args.glob:
        paths.extend(sorted(Path(args.root).glob(args.glob)))
    return paths


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate face-centered portrait crops.")
    parser.add_argument("paths", nargs="*", help="Image files to validate.")
    parser.add_argument("--glob", default="", help="Glob under --root.")
    parser.add_argument("--root", default=".", help="Root for --glob.")
    parser.add_argument("--center-y-min", type=float, default=DEFAULT_CENTER_Y_MIN)
    parser.add_argument("--center-y-max", type=float, default=DEFAULT_CENTER_Y_MAX)
    parser.add_argument("--min-top-margin", type=float, default=DEFAULT_MIN_TOP_MARGIN)
    parser.add_argument("--report", default="", help="Write JSON report.")
    parser.add_argument("--fail-on-error", action="store_true")
    args = parser.parse_args()

    paths = collect_paths(args)
    if not paths:
        print("No paths provided.", file=sys.stderr)
        sys.exit(2)

    results = [
        validate_one(
            p,
            center_y_min=args.center_y_min,
            center_y_max=args.center_y_max,
            min_top_margin=args.min_top_margin,
        )
        for p in paths
    ]

    passed = sum(1 for r in results if r.ok)
    failed = len(results) - passed
    print(f"Validated {len(results)} images: {passed} passed, {failed} failed")
    for r in results:
        status = "PASS" if r.ok else "FAIL"
        extra = f" y={r.face_center_y_ratio} top={r.top_margin_ratio} det={r.detector}"
        if r.issues:
            extra += f" | {', '.join(r.issues)}"
        print(f"  [{status}] {r.path}{extra}")

    if args.report:
        report_path = Path(args.report)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps([asdict(r) for r in results], indent=2), encoding="utf-8")
        print(f"Wrote report to {report_path}")

    if args.fail_on_error and failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
