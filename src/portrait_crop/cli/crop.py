"""portrait-crop CLI — single image processing."""

from __future__ import annotations

import argparse
from pathlib import Path

from portrait_crop.options import resolve_options
from portrait_crop.presets import PRESETS
from portrait_crop.process import process_image


def main() -> None:
    parser = argparse.ArgumentParser(description="Deterministic safe face-centered cropper.")
    parser.add_argument("--input", required=True, help="Input image path.")
    parser.add_argument("--output", required=True, help="Output image path.")
    parser.add_argument("--preset", choices=sorted(PRESETS.keys()), default="balanced")
    parser.add_argument("--output-size", type=int, default=None)
    parser.add_argument("--target-face-center-y", type=float, default=None)
    parser.add_argument("--background", choices=["remove", "keep"], default=None)
    parser.add_argument("--adjustment-level", choices=["none", "light", "medium", "strong"], default=None)
    parser.add_argument("--format", choices=["png", "webp", "jpg"], default=None)
    parser.add_argument("--quality", type=int, default=None)
    parser.add_argument("--debug-overlay", default="", help="Debug image with face/crop boxes.")
    parser.add_argument("--metadata", default="", help="JSON crop metadata path.")
    args = parser.parse_args()

    opts = resolve_options(
        args.preset,
        output_size=args.output_size,
        target_face_center_y=args.target_face_center_y,
        background=args.background,
        adjustment_level=args.adjustment_level,
        output_format=args.format,
        quality=args.quality,
    )
    debug = Path(args.debug_overlay) if args.debug_overlay else None
    meta = Path(args.metadata) if args.metadata else None
    crop = process_image(Path(args.input), Path(args.output), opts, debug, meta)
    print(f"[OK] wrote {args.output} (detector={crop.geometry.detector}, side={crop.side})")
    if debug:
        print(f"[OK] debug overlay {debug}")


if __name__ == "__main__":
    main()
