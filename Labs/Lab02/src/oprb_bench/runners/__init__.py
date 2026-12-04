"""Runner factory for all 8 OPRB benchmark models."""

from __future__ import annotations

from .base import BaseModelRunner, PredictionOutput
from .deepseek_ocr2_runner import DeepSeekOCR2Runner
from .glm_ocr_runner import GlmOcrRunner
from .paddle_ocr_runner import PaddleOCRv5Runner
from .paddle_vl_runner import PaddleOCRVL16Runner
from .qwen_vl_runner import QwenVLRunner
from .surya_runner import SuryaOCRRunner
from .tesseract_runner import TesseractRunner


def create_runner(model_key: str, **kwargs) -> BaseModelRunner:
    if model_key == "tesseract":
        return TesseractRunner(**kwargs)
    if model_key == "ppocr_v5":
        return PaddleOCRv5Runner(**kwargs)
    if model_key == "surya":
        return SuryaOCRRunner(**kwargs)
    if model_key == "paddleocr_vl_1_6":
        return PaddleOCRVL16Runner(**kwargs)
    if model_key == "glm_ocr":
        return GlmOcrRunner(**kwargs)
    if model_key == "deepseek_ocr_2":
        return DeepSeekOCR2Runner(**kwargs)
    if model_key in ("qwen2_5_vl_3b", "qwen3_vl_4b"):
        return QwenVLRunner(model_key=model_key, **kwargs)
    raise KeyError(f"Unsupported model key: {model_key}")


__all__ = [
    "BaseModelRunner",
    "PredictionOutput",
    "TesseractRunner",
    "PaddleOCRv5Runner",
    "SuryaOCRRunner",
    "PaddleOCRVL16Runner",
    "GlmOcrRunner",
    "DeepSeekOCR2Runner",
    "QwenVLRunner",
    "create_runner",
]
