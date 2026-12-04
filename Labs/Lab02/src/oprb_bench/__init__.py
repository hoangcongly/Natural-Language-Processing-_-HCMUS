"""OPRB Lightweight VLM & OCR Benchmark Toolkit (HCMUS NLP Lab 02)."""

from .config import MODEL_REGISTRY, ModelSpec, get_model_spec
from .metrics import (
    bag_of_words_prf,
    clean_text,
    compute_dual_metrics,
    compute_metrics,
    read_gt_records,
    read_gt_tokens,
    strip_markup,
)

__all__ = [
    "MODEL_REGISTRY",
    "ModelSpec",
    "get_model_spec",
    "read_gt_tokens",
    "read_gt_records",
    "clean_text",
    "strip_markup",
    "bag_of_words_prf",
    "compute_metrics",
    "compute_dual_metrics",
]
