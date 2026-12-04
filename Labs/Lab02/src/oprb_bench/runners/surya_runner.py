"""Model 3: Surya OCR (Transformer-based OCR + reading order for academic documents)."""

from __future__ import annotations

import time
from typing import Any, List, Sequence

from PIL import Image

from ..config import get_model_spec
from .base import BaseModelRunner, PredictionOutput, _sync_cuda


def _extract_surya_text(page_pred: Any) -> str:
    if hasattr(page_pred, "text_lines") and page_pred.text_lines:
        return "\n".join(
            str(line.text).strip()
            for line in page_pred.text_lines
            if getattr(line, "text", None) and str(line.text).strip()
        )
    if isinstance(page_pred, dict) and "text_lines" in page_pred:
        return "\n".join(
            str(line.get("text", "")).strip()
            for line in page_pred["text_lines"]
            if str(line.get("text", "")).strip()
        )
    return str(page_pred).strip()


class SuryaOCRRunner(BaseModelRunner):
    """Supports both modern Surya v2+ (`SuryaInferenceManager`) and v0.13-0.17 (`FoundationPredictor`)."""

    def __init__(self, **kwargs) -> None:
        super().__init__(spec=get_model_spec("surya"), backend="surya-auto", **kwargs)
        self.manager = None
        self.det_predictor = None
        self.rec_predictor = None
        self._api_mode = "unknown"

    def load(self) -> None:
        # 1. Modern Surya v2 / v2.5+ API (SuryaInferenceManager)
        try:
            from surya.inference import SuryaInferenceManager
            from surya.recognition import RecognitionPredictor

            self.manager = SuryaInferenceManager()
            self.rec_predictor = RecognitionPredictor(self.manager)
            self._api_mode = "v2_manager"
            self.backend = "surya-v2-manager"
            print("[Surya] Loaded Surya v2+ via SuryaInferenceManager")
            return
        except ImportError:
            pass

        # 2. Surya v0.13–0.17 API (FoundationPredictor + DetectionPredictor + RecognitionPredictor)
        try:
            from surya.detection import DetectionPredictor
            from surya.foundation import FoundationPredictor
            from surya.recognition import RecognitionPredictor

            foundation = FoundationPredictor()
            self.det_predictor = DetectionPredictor()
            self.rec_predictor = RecognitionPredictor(foundation)
            self._api_mode = "v1_foundation"
            self.backend = "surya-v1-foundation"
            print("[Surya] Loaded Surya via FoundationPredictor + DetectionPredictor")
            return
        except ImportError:
            pass

        # 3. Older Surya v0.9–0.12 API (RecognitionPredictor() + DetectionPredictor())
        from surya.detection import DetectionPredictor
        from surya.recognition import RecognitionPredictor

        self.det_predictor = DetectionPredictor()
        self.rec_predictor = RecognitionPredictor()
        self._api_mode = "v0_legacy"
        self.backend = "surya-v0-legacy"
        print("[Surya] Loaded Surya via legacy RecognitionPredictor + DetectionPredictor")

    def _infer_images(self, images: List[Image.Image]) -> List[Any]:
        if self._api_mode == "v2_manager":
            return self.rec_predictor(images)
        if self._api_mode == "v1_foundation":
            return self.rec_predictor(images, det_predictor=self.det_predictor)
        return self.rec_predictor(images, [["en"]] * len(images), self.det_predictor)

    def predict_one(self, image_path: str) -> PredictionOutput:
        _sync_cuda()
        t0 = time.perf_counter()
        with Image.open(image_path) as im:
            rgb = im.convert("RGB")
        preds = self._infer_images([rgb])
        _sync_cuda()
        elapsed = time.perf_counter() - t0
        text = _extract_surya_text(preds[0]) if preds else ""
        return PredictionOutput(text=text, latency_sec=elapsed)

    def predict_batch(self, image_paths: Sequence[str]) -> List[PredictionOutput]:
        if len(image_paths) <= 1:
            return [self.predict_one(p) for p in image_paths]
        _sync_cuda()
        t0 = time.perf_counter()
        images = []
        for p in image_paths:
            with Image.open(p) as im:
                images.append(im.convert("RGB"))
        preds = self._infer_images(images)
        _sync_cuda()
        per_img = (time.perf_counter() - t0) / max(1, len(images))
        return [
            PredictionOutput(text=_extract_surya_text(pred), latency_sec=per_img)
            for pred in preds
        ]

    def unload(self) -> None:
        if self.manager is not None and hasattr(self.manager, "stop"):
            try:
                self.manager.stop()
            except Exception:
                pass
        self.manager = None
        self.det_predictor = None
        self.rec_predictor = None
        super().unload()
