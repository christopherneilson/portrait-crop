"""Manifest-driven batch portrait processing."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, List, Optional

import yaml

from portrait_crop.options import resolve_options
from portrait_crop.process import process_image
from portrait_crop.types import CropOptions
from portrait_crop.validate import validate_one


@dataclass
class BatchJob:
    id: str
    input: Path
    output: Path
    preset: Optional[str] = None
    source: Optional[Path] = None
    debug_overlay: Optional[Path] = None
    metadata: Optional[Path] = None


@dataclass
class BatchDefaults:
    preset: str = "balanced"
    background: Optional[str] = None
    output_size: Optional[int] = None
    adjustment_level: Optional[str] = None
    output_format: Optional[str] = None
    validate: bool = True
    skip_existing: bool = False


@dataclass
class BatchResult:
    job_id: str
    ok: bool
    detail: str
    validation_issues: List[str] = field(default_factory=list)


def load_manifest(manifest_path: Path, base_dir: Optional[Path] = None) -> tuple[BatchDefaults, List[BatchJob]]:
    base = base_dir or manifest_path.parent
    raw = yaml.safe_load(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("Manifest must be a YAML mapping")

    defaults_raw = raw.get("defaults") or {}
    defaults = BatchDefaults(
        preset=defaults_raw.get("preset", "balanced"),
        background=defaults_raw.get("background"),
        output_size=defaults_raw.get("output_size"),
        adjustment_level=defaults_raw.get("adjustment_level"),
        output_format=defaults_raw.get("output_format"),
        validate=defaults_raw.get("validate", True),
        skip_existing=defaults_raw.get("skip_existing", False),
    )

    jobs: List[BatchJob] = []
    for entry in raw.get("jobs") or []:
        job_id = entry.get("id") or entry.get("name")
        if not job_id:
            raise ValueError("Each job requires an id")
        inp = base / entry["input"]
        out = base / entry["output"]
        src = base / entry["source"] if entry.get("source") else None
        dbg = base / entry["debug_overlay"] if entry.get("debug_overlay") else None
        meta = base / entry["metadata"] if entry.get("metadata") else None
        jobs.append(
            BatchJob(
                id=str(job_id),
                input=inp,
                output=out,
                preset=entry.get("preset"),
                source=src,
                debug_overlay=dbg,
                metadata=meta,
            )
        )
    return defaults, jobs


def jobs_from_directory(
    input_dir: Path,
    output_dir: Path,
    pattern: str = "*",
    suffix: str = "-balanced.png",
) -> List[BatchJob]:
    jobs: List[BatchJob] = []
    for inp in sorted(input_dir.glob(pattern)):
        if not inp.is_file():
            continue
        stem = inp.stem
        out_name = f"{stem}{suffix}" if suffix.startswith("-") else f"{stem}-{suffix}"
        jobs.append(
            BatchJob(
                id=stem,
                input=inp,
                output=output_dir / out_name,
            )
        )
    return jobs


def _opts_for_job(defaults: BatchDefaults, job: BatchJob) -> CropOptions:
    preset = job.preset or defaults.preset
    return resolve_options(
        preset,
        output_size=defaults.output_size,
        background=defaults.background,
        adjustment_level=defaults.adjustment_level,
        output_format=defaults.output_format,
    )


def run_batch(
    jobs: List[BatchJob],
    defaults: Optional[BatchDefaults] = None,
    *,
    dry_run: bool = False,
    debug_overlay_dir: Optional[Path] = None,
    fail_fast: bool = False,
) -> List[BatchResult]:
    defaults = defaults or BatchDefaults()
    results: List[BatchResult] = []

    for job in jobs:
        if not job.input.exists():
            results.append(BatchResult(job.id, False, f"input missing: {job.input}"))
            if fail_fast:
                break
            continue

        if defaults.skip_existing and job.output.exists():
            results.append(BatchResult(job.id, True, "skipped (exists)"))
            continue

        if dry_run:
            results.append(BatchResult(job.id, True, f"dry-run -> {job.output}"))
            continue

        opts = _opts_for_job(defaults, job)
        debug_path = job.debug_overlay
        if debug_path is None and debug_overlay_dir is not None:
            debug_path = debug_overlay_dir / f"{job.id}-debug.jpg"

        meta_path = job.metadata or job.output.with_suffix(".json")

        try:
            if opts.background == "remove":
                try:
                    import rembg  # noqa: F401
                except ImportError:
                    results.append(
                        BatchResult(
                            job.id,
                            False,
                            "rembg not installed; pip install 'portrait-crop[bg]' or set background: keep",
                        )
                    )
                    if fail_fast:
                        break
                    continue

            process_image(job.input, job.output, opts, debug_path, meta_path)

            if defaults.validate:
                vr = validate_one(job.output)
                if not vr.ok:
                    results.append(
                        BatchResult(
                            job.id,
                            False,
                            "validation failed",
                            list(vr.issues),
                        )
                    )
                    if fail_fast:
                        break
                    continue

            results.append(BatchResult(job.id, True, str(job.output)))
        except Exception as e:
            results.append(BatchResult(job.id, False, str(e)))
            if fail_fast:
                break

    return results


def write_batch_report(results: List[BatchResult], report_path: Path) -> None:
    report_path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["id,status,detail,issues"]
    for r in results:
        status = "OK" if r.ok else "FAIL"
        issues = ";".join(r.validation_issues)
        detail = r.detail.replace(",", ";")
        lines.append(f"{r.job_id},{status},{detail},{issues}")
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    json_path = report_path.with_suffix(".json")
    json_path.write_text(
        json.dumps([{"id": r.job_id, "ok": r.ok, "detail": r.detail, "issues": r.validation_issues} for r in results], indent=2),
        encoding="utf-8",
    )
