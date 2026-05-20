"""Batch manifest tests."""

from pathlib import Path

import yaml

from portrait_crop.batch import load_manifest, run_batch, BatchDefaults


def test_load_manifest(tmp_path: Path):
    manifest = tmp_path / "jobs.yaml"
    manifest.write_text(
        yaml.dump(
            {
                "defaults": {"preset": "tight", "validate": False},
                "jobs": [
                    {"id": "a", "input": "in/a.jpg", "output": "out/a.png"},
                ],
            }
        ),
        encoding="utf-8",
    )
    defaults, jobs = load_manifest(manifest)
    assert defaults.preset == "tight"
    assert len(jobs) == 1
    assert jobs[0].id == "a"


def test_batch_dry_run(tmp_path: Path):
    inp = tmp_path / "in.jpg"
    import numpy as np
    import cv2

    cv2.imwrite(str(inp), np.zeros((100, 100, 3), dtype=np.uint8))
    from portrait_crop.batch import BatchJob

    jobs = [BatchJob(id="x", input=inp, output=tmp_path / "out.png")]
    results = run_batch(jobs, BatchDefaults(validate=False), dry_run=True)
    assert results[0].ok
    assert "dry-run" in results[0].detail
