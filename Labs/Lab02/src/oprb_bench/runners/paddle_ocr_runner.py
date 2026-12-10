"""Model 2: PaddleOCR (PP-OCRv6 medium) 2-stage lightweight modular OCR pipeline."""

from __future__ import annotations

import time
from typing import Any, List, Optional

from ..config import get_model_spec
from .base import BaseModelRunner, PredictionOutput


def _extract_paddle_texts(result: Any) -> str:
    """Extract recognized text lines from PaddleOCR 3.x (predict) or legacy 2.x (ocr) outputs."""
    lines: List[str] = []
    if result is None:
        return ""
    for item in result:
        if item is None:
            continue
        # PaddleOCR 3.x Result object (dict-like or .json)
        if isinstance(item, dict) and "rec_texts" in item:
            lines.extend([str(t).strip() for t in item["rec_texts"] if str(t).strip()])
            continue
        try:
            rec_texts = item["rec_texts"]
            if rec_texts:
                lines.extend([str(t).strip() for t in rec_texts if str(t).strip()])
                continue
        except Exception:
            pass
        if hasattr(item, "json") and isinstance(item.json, dict):
            res_body = item.json.get("res", item.json)
            if isinstance(res_body, dict) and "rec_texts" in res_body:
                lines.extend([str(t).strip() for t in res_body["rec_texts"] if str(t).strip()])
                continue
        # Legacy PaddleOCR 2.x nested list: [[box, (text, score)], ...]
        if isinstance(item, list):
            for det in item:
                if isinstance(det, (list, tuple)) and len(det) >= 2:
                    rec = det[1]
                    if isinstance(rec, (list, tuple)) and rec and str(rec[0]).strip():
                        lines.append(str(rec[0]).strip())
    return "\n".join(lines).strip()


class PaddleOCRv5Runner(BaseModelRunner):
    """PaddleOCR PP-OCRv6 medium runner using PaddleOCR 3.x `predict()` API.

    The model names are pinned to what paddleocr 3.8.0 loads by default for lang="en"
    (the models used for the reported results), so a rerun with a newer paddleocr
    does not silently switch models.
    """

    def __init__(
        self,
        lang: str = "en",
        device: Optional[str] = None,
        text_detection_model_name: Optional[str] = "PP-OCRv6_medium_det",
        text_recognition_model_name: Optional[str] = "PP-OCRv6_medium_rec",
        **kwargs,
    ) -> None:
        super().__init__(spec=get_model_spec("ppocr_v5"), backend="paddleocr-3.x", **kwargs)
        self.lang = lang
        self.device = device
        self.text_detection_model_name = text_detection_model_name
        self.text_recognition_model_name = text_recognition_model_name
        self.ocr = None

    def load(self) -> None:
        from paddleocr import PaddleOCR

        init_kwargs = {
            "lang": self.lang,
            "use_doc_orientation_classify": False,
            "use_doc_unwarping": False,
            "use_textline_orientation": False,
        }
        if self.device:
            init_kwargs["device"] = self.device
        if self.text_detection_model_name:
            init_kwargs["text_detection_model_name"] = self.text_detection_model_name
        if self.text_recognition_model_name:
            init_kwargs["text_recognition_model_name"] = self.text_recognition_model_name

        try:
            self.ocr = PaddleOCR(**init_kwargs)
            self._use_predict_api = hasattr(self.ocr, "predict")
        except TypeError:
            # Fallback for older PaddleOCR 2.x
            self.ocr = PaddleOCR(use_angle_cls=False, lang=self.lang, show_log=False)
            self._use_predict_api = False
            self.backend = "paddleocr-2.x"
        print(f"[PP-OCRv6] Loaded PaddleOCR (backend={self.backend}, lang={self.lang})")

    def predict_one(self, image_path: str) -> PredictionOutput:
        t0 = time.perf_counter()
        if self._use_predict_api:
            res = self.ocr.predict(image_path)
        else:
            res = self.ocr.ocr(image_path, cls=False)
        elapsed = time.perf_counter() - t0
        text = _extract_paddle_texts(res)
        return PredictionOutput(text=text, latency_sec=elapsed)

    def unload(self) -> None:
        self.ocr = None
        super().unload()

    def extra_config_metadata(self) -> dict:
        return {
            "lang": self.lang,
            "text_detection_model_name": self.text_detection_model_name,
            "text_recognition_model_name": self.text_recognition_model_name,
        }
