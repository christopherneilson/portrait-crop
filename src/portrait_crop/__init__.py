"""Deterministic, identity-preserving face-centered portrait cropping."""

from portrait_crop.batch import BatchJob, BatchResult, load_manifest, run_batch
from portrait_crop.categorize import PortraitReport, build_catalog, classify_portrait
from portrait_crop.options import resolve_options
from portrait_crop.presets import PRESETS
from portrait_crop.process import process_image
from portrait_crop.types import CropOptions, CropResult, FaceGeometry, MarginProfile
from portrait_crop.validate import ValidationResult, validate_one

__version__ = "0.1.0"

__all__ = [
    "__version__",
    "PRESETS",
    "BatchJob",
    "BatchResult",
    "CropOptions",
    "CropResult",
    "FaceGeometry",
    "MarginProfile",
    "PortraitReport",
    "ValidationResult",
    "build_catalog",
    "classify_portrait",
    "load_manifest",
    "process_image",
    "resolve_options",
    "run_batch",
    "validate_one",
]
