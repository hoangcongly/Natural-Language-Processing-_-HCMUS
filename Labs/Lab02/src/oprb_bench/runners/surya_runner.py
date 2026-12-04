"""Model 3: Surya OCR (Transformer-based OCR + reading order for academic documents)."""

from __future__ import annotations

import html
import re
import time
from typing import Any, List, Sequence

from PIL import Image

from ..config import get_model_spec
from .base import BaseModelRunner, PredictionOutput, _sync_cuda


_HTML_TAG = re.compile(r"<[^>]+>")


def _extract_surya_text(page_pred: Any) -> str:
    """Return plain text from one Surya page prediction.

    Supports v0.13-0.17 (`.text_lines`) and v0.20+ (`.blocks` carrying HTML). An unknown schema
    raises instead of silently scoring the object's repr() as if it were OCR output, and a
    page with no detected lines yields "" (previously it also fell through to repr()).
    """
    lines = getattr(page_pred, "text_lines", None)
    if lines is None and isinstance(page_pred, dict):
        lines = page_pred.get("text_lines")
    if lines is not None:
        out = []
        for line in lines:
            txt = line.get("text", "") if isinstance(line, dict) else getattr(line, "text", "")
            if txt and str(txt).strip():
                out.append(str(txt).strip())
        return "\n".join(out)

    blocks = getattr(page_pred, "blocks", None)
    if blocks is None and isinstance(page_pred, dict):
        blocks = page_pred.get("blocks")
    if blocks is not None:
        out = []
        for blk in blocks:
            if isinstance(blk, dict):
                raw = blk.get("html") or blk.get("text") or ""
            else:
                raw = getattr(blk, "html", None) or getattr(blk, "text", None) or ""
            txt = " ".join(html.unescape(_HTML_TAG.sub(" ", str(raw))).split())
            if txt:
                out.append(txt)
        return "\n".join(out)

    raise ValueError(f"Unrecognized Surya prediction schema: {type(page_pred).__name__}")


class SuryaOCRRunner(BaseModelRunner):
    """Supports both modern Surya v2+ (`SuryaInferenceManager`) and v0.13-0.17 (`FoundationPredictor`)."""

    def __init__(self, **kwargs) -> None:
        super().__init__(spec=get_model_spec("surya"), backend="surya-auto", **kwargs)
        self.manager = None
        self.det_predictor = None
        self.rec_predictor = None
        self._api_mode = "unknown"

    def load(self) -> None:
        import os

        try:
            import torch

            if torch.cuda.is_available():
                os.environ.setdefault("TORCH_DEVICE", "cuda")
        except ImportError:
            pass

        # 1. Surya >= 0.20 API (SuryaInferenceManager). NOTE: it spawns its own vLLM server via
        #    Docker/Podman, which molab does not provide -> the orchestrator pins surya-ocr==0.17.1
        #    so that path 2 below is used.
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
