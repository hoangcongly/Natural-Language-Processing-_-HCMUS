"""Model 4: PaddleOCR-VL-1.6 (PP-DocLayoutV3 + 0.9B VLM, #1 OmniDocBench v1.6)."""

from __future__ import annotations

import time
from typing import Any, List, Optional

from ..config import get_model_spec
from .base import BaseModelRunner, PredictionOutput


def _extract_paddle_vl_text(output: Any) -> str:
    """Extract ordered text/markdown from PaddleOCRVL predict() results."""
    chunks: List[str] = []
    if output is None:
        return ""
    for res in output:
        if res is None:
            continue
        # Primary: res.markdown (dict with 'markdown_texts' or plain str)
        md = getattr(res, "markdown", None)
        if isinstance(md, dict):
            txt = md.get("markdown_texts") or md.get("text") or ""
            if isinstance(txt, list):
                txt = "\n".join(str(x) for x in txt if x)
            if str(txt).strip():
                chunks.append(str(txt).strip())
                continue
        elif isinstance(md, str) and md.strip():
            chunks.append(md.strip())
            continue

        # Secondary: structured parsing blocks in res.json
        js = getattr(res, "json", None)
        if isinstance(js, dict):
            body = js.get("res", js)
            if isinstance(body, dict):
                blocks = body.get("parsing_res_list") or body.get("blocks") or []
                block_texts = []
                for blk in blocks:
                    if isinstance(blk, dict):
                        content = blk.get("block_content") or blk.get("content") or blk.get("text") or ""
                        if str(content).strip():
                            block_texts.append(str(content).strip())
                if block_texts:
                    chunks.append("\n".join(block_texts))
                    continue
        if isinstance(res, dict) and "markdown_texts" in res:
            chunks.append(str(res["markdown_texts"]).strip())
    return "\n\n".join(c for c in chunks if c).strip()


class PaddleOCRVL16Runner(BaseModelRunner):
    """Official PaddleOCRVL v1.6 2-stage pipeline (PP-DocLayoutV3 + PaddleOCR-VL-1.6-0.9B)."""

    def __init__(
        self,
        pipeline_version: str = "v1.6",
        vl_rec_backend: Optional[str] = None,
        vl_rec_server_url: Optional[str] = None,
        vl_rec_api_model_name: str = "PaddlePaddle/PaddleOCR-VL-1.6",
        use_layout_detection: bool = True,
        **kwargs,
    ) -> None:
        backend_label = f"paddleocr-vl-{pipeline_version}"
        if vl_rec_backend:
            backend_label += f"-{vl_rec_backend}"
        super().__init__(
            spec=get_model_spec("paddleocr_vl_1_6"),
            backend=backend_label,
            **kwargs,
        )
        self.pipeline_version = pipeline_version
        self.vl_rec_backend = vl_rec_backend
        self.vl_rec_server_url = vl_rec_server_url
        self.vl_rec_api_model_name = vl_rec_api_model_name
        self.use_layout_detection = use_layout_detection
        self.pipeline = None

    def load(self) -> None:
        from paddleocr import PaddleOCRVL

        init_kwargs: dict = {
            "pipeline_version": self.pipeline_version,
            "use_layout_detection": self.use_layout_detection,
            "use_doc_orientation_classify": False,
            "use_doc_unwarping": False,
        }
        if self.vl_rec_backend:
            init_kwargs["vl_rec_backend"] = self.vl_rec_backend
        if self.vl_rec_server_url:
            init_kwargs["vl_rec_server_url"] = self.vl_rec_server_url
            init_kwargs["vl_rec_api_model_name"] = self.vl_rec_api_model_name

        try:
            self.pipeline = PaddleOCRVL(**init_kwargs)
        except TypeError:
            # Minimal kwargs fallback across PaddleOCR 3.6.x minor releases
            minimal = {"pipeline_version": self.pipeline_version}
            if self.vl_rec_backend and self.vl_rec_server_url:
                minimal["vl_rec_backend"] = self.vl_rec_backend
                minimal["vl_rec_server_url"] = self.vl_rec_server_url
                minimal["vl_rec_api_model_name"] = self.vl_rec_api_model_name
            self.pipeline = PaddleOCRVL(**minimal)
        print(f"[PaddleOCR-VL-1.6] Loaded pipeline (version={self.pipeline_version}, backend={self.backend})")

    def predict_one(self, image_path: str) -> PredictionOutput:
        t0 = time.perf_counter()
        output = self.pipeline.predict(image_path)
        elapsed = time.perf_counter() - t0
        text = _extract_paddle_vl_text(output)
        return PredictionOutput(text=text, latency_sec=elapsed)

    def unload(self) -> None:
        self.pipeline = None
        super().unload()

    def extra_config_metadata(self) -> dict:
        return {
            "pipeline_version": self.pipeline_version,
            "vl_rec_backend": self.vl_rec_backend or "native",
            "use_layout_detection": self.use_layout_detection,
        }
