"""Rule-based portrait classification and catalog generation."""

from __future__ import annotations

import csv
import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, List, Optional

from PIL import Image

from portrait_crop.validate import ValidationResult, validate_one

CATEGORIES = (
    "ready",
    "validation_failed",
    "fallback_detection",
    "unreadable",
)


@dataclass
class PortraitReport:
    path: str
    category: str
    tags: List[str] = field(default_factory=list)
    validation: Optional[dict[str, Any]] = None
    source_path: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _source_tags(source_path: Optional[Path]) -> List[str]:
    if source_path is None or not source_path.exists():
        return []
    tags: List[str] = []
    try:
        with Image.open(source_path) as im:
            w, h = im.size
            if w != h:
                tags.append("non_square_source")
    except OSError:
        tags.append("source_unreadable")
    return tags


def _output_tags(path: Path, validation: ValidationResult) -> List[str]:
    tags: List[str] = [f"detector:{validation.detector}"]
    if validation.issues:
        for issue in validation.issues:
            if issue.startswith("face_too_high"):
                tags.append("face_too_high")
            elif issue.startswith("face_too_low"):
                tags.append("face_too_low")
            elif issue.startswith("low_top_margin"):
                tags.append("low_top_margin")
            elif issue == "possible_head_cutoff":
                tags.append("possible_head_cutoff")
            elif issue == "unreadable":
                tags.append("unreadable")
    try:
        with Image.open(path) as im:
            if im.mode in ("RGBA", "LA") or (hasattr(im, "info") and im.format == "PNG"):
                if im.mode == "RGBA" or (im.mode == "P" and "transparency" in im.info):
                    tags.append("transparent_png")
    except OSError:
        pass
    return list(dict.fromkeys(tags))


def classify_portrait(
    path: Path,
    source_path: Optional[Path] = None,
    **validate_kwargs: Any,
) -> PortraitReport:
    """Classify a portrait output into a primary category with tags."""
    result = validate_one(path, **validate_kwargs)
    tags = _output_tags(path, result)
    tags.extend(_source_tags(source_path))

    if "unreadable" in result.issues or result.detector == "none":
        category = "unreadable"
    elif result.detector == "fallback":
        category = "fallback_detection"
        if result.ok:
            tags.append("passed_despite_fallback")
    elif result.ok:
        category = "ready"
    else:
        category = "validation_failed"

    return PortraitReport(
        path=str(path),
        category=category,
        tags=tags,
        validation=result.to_dict(),
        source_path=str(source_path) if source_path else None,
    )


def build_catalog(
    paths: List[Path],
    sources: Optional[dict[str, Path]] = None,
    **validate_kwargs: Any,
) -> List[PortraitReport]:
    sources = sources or {}
    reports: List[PortraitReport] = []
    for p in paths:
        key = str(p)
        src = sources.get(key) or sources.get(p.name)
        reports.append(classify_portrait(p, src, **validate_kwargs))
    return reports


def write_catalog_json(reports: List[PortraitReport], out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "count": len(reports),
        "by_category": {
            cat: sum(1 for r in reports if r.category == cat) for cat in CATEGORIES
        },
        "portraits": [r.to_dict() for r in reports],
    }
    out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def write_catalog_csv(reports: List[PortraitReport], out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["path", "category", "tags", "detector", "face_center_y", "top_margin", "ok"],
        )
        writer.writeheader()
        for r in reports:
            v = r.validation or {}
            writer.writerow(
                {
                    "path": r.path,
                    "category": r.category,
                    "tags": ";".join(r.tags),
                    "detector": v.get("detector", ""),
                    "face_center_y": v.get("face_center_y_ratio", ""),
                    "top_margin": v.get("top_margin_ratio", ""),
                    "ok": v.get("ok", ""),
                }
            )
