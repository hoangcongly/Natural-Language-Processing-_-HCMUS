"""Model 5: GLM-OCR (0.9B — CogViT 0.4B + GLM 0.5B, #1 OmniDocBench v1.5)."""

from __future__ import annotations

import base64
import io
import time
from concurrent.futures import ThreadPoolExecutor
from typing import List, Optional, Sequence

from PIL import Image

from ..config import get_model_spec
from .base import BaseModelRunner, PredictionOutput, _sync_cuda


def _load_rgb_resized(image_path: str, max_side: int = 2048) -> Image.Image:
    with Image.open(image_path) as im:
        rgb = im.convert("RGB")
    w, h = rgb.size
    if max_side > 0 and max(w, h) > max_side:
        scale = max_side / float(max(w, h))
        rgb = rgb.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.BICUBIC)
    return rgb


def _image_to_data_url(image: Image.Image) -> str:
    buf = io.BytesIO()
    image.save(buf, format="JPEG", quality=95)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"


class GlmOcrRunner(BaseModelRunner):
    """GLM-OCR (`zai-org/GLM-OCR`) runner supporting vLLM offline, vLLM OpenAI server, and Transformers."""

    def __init__(
        self,
        backend: str = "auto",  # "auto" | "vllm" | "vllm-server" | "transformers"
        server_url: str = "http://localhost:8000/v1",
        max_side: int = 2048,
        gpu_memory_utilization: float = 0.85,
        max_num_seqs: int = 32,
        **kwargs,
    ) -> None:
        super().__init__(spec=get_model_spec("glm_ocr"), backend=backend, **kwargs)
        self.server_url = server_url
        self.max_side = max_side
        self.gpu_memory_utilization = gpu_memory_utilization
        self.max_num_seqs = max_num_seqs
        self.llm = None
        self.sampling_params = None
        self.prompt_text = None
        self.processor = None
        self.model = None
        self.client = None

    def load(self) -> None:
        model_id = self.spec.hf_or_pkg_id
        if self.backend == "vllm-server":
            from openai import OpenAI

            self.client = OpenAI(api_key="EMPTY", base_url=self.server_url, timeout=600)
            print(f"[GLM-OCR] Connected to local vLLM server at {self.server_url}")
            return

        if self.backend in ("auto", "vllm"):
            try:
                from vllm import LLM, SamplingParams

                self.llm = LLM(
                    model=model_id,
                    dtype="bfloat16",
                    trust_remote_code=True,
                    limit_mm_per_prompt={"image": 1},
                    max_num_seqs=self.max_num_seqs,
                    gpu_memory_utilization=self.gpu_memory_utilization,
                )
                # Render prompt via AutoProcessor (loads chat_template.jinja for GLM-OCR),
                # falling back to tokenizer or the verified GLM-OCR jinja template string.
                messages = [
                    {
                        "role": "user",
                        "content": [
                            {"type": "image"},
                            {"type": "text", "text": self.prompt},
                        ],
                    }
                ]
                prompt_text = ""
                try:
                    from transformers import AutoProcessor

                    proc = AutoProcessor.from_pretrained(model_id, trust_remote_code=True)
                    prompt_text = proc.apply_chat_template(
                        messages, tokenize=False, add_generation_prompt=True
                    )
                except Exception:
                    try:
                        prompt_text = self.llm.get_tokenizer().apply_chat_template(
                            messages, tokenize=False, add_generation_prompt=True
                        )
                    except Exception:
                        prompt_text = ""
                if "<|image|>" not in prompt_text:
                    # Exact fallback from zai-org/GLM-OCR chat_template.jinja
                    prompt_text = (
                        "[gMASK]<sop><|user|>\n"
                        "<|begin_of_image|><|image|><|end_of_image|>\n"
                        f"{self.prompt}<|assistant|>\n"
                    )
                self.prompt_text = prompt_text

                self.sampling_params = SamplingParams(
                    temperature=0.0,
                    max_tokens=self.max_new_tokens,
                )
                self.backend = "vllm"
                print(f"[GLM-OCR] Loaded {model_id} with vLLM (BF16)")
                return
            except Exception as exc:
                if self.backend == "vllm":
                    raise
                print(f"[GLM-OCR] vLLM init unavailable ({exc!r}); falling back to Transformers BF16.")

        # Transformers BF16 backend (prefers official GlmOcrForConditionalGeneration)
        import torch
        from transformers import AutoModelForImageTextToText, AutoProcessor

        self.processor = AutoProcessor.from_pretrained(model_id, trust_remote_code=True)
        try:
            from transformers import GlmOcrForConditionalGeneration

            model_cls = GlmOcrForConditionalGeneration
        except ImportError:
            model_cls = AutoModelForImageTextToText
        self.model = model_cls.from_pretrained(
            model_id,
            torch_dtype=torch.bfloat16,
            device_map="auto",
            trust_remote_code=True,
        )
        self.model.eval()
        self.backend = "transformers"
        print(f"[GLM-OCR] Loaded {model_id} with Transformers ({model_cls.__name__}, BF16)")

    def _predict_server_one(self, image_path: str) -> PredictionOutput:
        t0 = time.perf_counter()
        img = _load_rgb_resized(image_path, self.max_side)
        resp = self.client.chat.completions.create(
            model=self.spec.hf_or_pkg_id,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "image_url", "image_url": {"url": _image_to_data_url(img)}},
                        {"type": "text", "text": self.prompt},
                    ],
                }
            ],
            max_tokens=self.max_new_tokens,
            temperature=0.0,
        )
        elapsed = time.perf_counter() - t0
        choice = resp.choices[0]
        text = (choice.message.content or "").strip()
        n_tok = int(getattr(resp.usage, "completion_tokens", 0) or 0)
        truncated = (choice.finish_reason == "length") or (n_tok >= self.max_new_tokens)
        return PredictionOutput(
            text=text,
            latency_sec=elapsed,
            generated_tokens=n_tok,
            possibly_truncated=truncated,
        )

    def _predict_transformers_one(self, image_path: str) -> PredictionOutput:
        import torch

        _sync_cuda()
        t0 = time.perf_counter()
        img = _load_rgb_resized(image_path, self.max_side)
        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "image", "image": img},
                    {"type": "text", "text": self.prompt},
                ],
            }
        ]
        try:
            inputs = self.processor.apply_chat_template(
                messages,
                tokenize=True,
                add_generation_prompt=True,
                return_dict=True,
                return_tensors="pt",
            ).to(self.model.device)
        except Exception:
            prompt_text = (
                "[gMASK]<sop><|user|>\n"
                "<|begin_of_image|><|image|><|end_of_image|>\n"
                f"{self.prompt}<|assistant|>\n"
            )
            inputs = self.processor(
                text=[prompt_text], images=[img], return_tensors="pt"
            ).to(self.model.device)
        inputs.pop("token_type_ids", None)

        with torch.inference_mode():
            out_ids = self.model.generate(
                **inputs,
                max_new_tokens=self.max_new_tokens,
                do_sample=False,
            )
        new_ids = out_ids[0, inputs["input_ids"].shape[-1] :]
        text = self.processor.decode(
            new_ids, skip_special_tokens=True, clean_up_tokenization_spaces=False
        ).strip()
        _sync_cuda()
        elapsed = time.perf_counter() - t0
        n_tok = int(new_ids.numel())
        return PredictionOutput(
            text=text,
            latency_sec=elapsed,
            generated_tokens=n_tok,
            possibly_truncated=n_tok >= self.max_new_tokens,
        )

    def predict_one(self, image_path: str) -> PredictionOutput:
        if self.backend == "vllm-server":
            return self._predict_server_one(image_path)
        if self.backend == "transformers":
            return self._predict_transformers_one(image_path)
        return self.predict_batch([image_path])[0]

    def predict_batch(self, image_paths: Sequence[str]) -> List[PredictionOutput]:
        if self.backend == "vllm-server":
            if len(image_paths) <= 1:
                return [self._predict_server_one(image_paths[0])]
            with ThreadPoolExecutor(max_workers=min(16, len(image_paths))) as pool:
                return list(pool.map(self._predict_server_one, image_paths))

        if self.backend == "transformers":
            return [self._predict_transformers_one(p) for p in image_paths]

        _sync_cuda()
        t0 = time.perf_counter()
        batch_inputs = [
            {
                "prompt": self.prompt_text,
                "multi_modal_data": {"image": _load_rgb_resized(p, self.max_side)},
            }
            for p in image_paths
        ]
        outputs = self.llm.generate(batch_inputs, self.sampling_params, use_tqdm=False)
        _sync_cuda()
        per_img = (time.perf_counter() - t0) / max(1, len(image_paths))
        results: List[PredictionOutput] = []
        for out in outputs:
            cand = out.outputs[0]
            n_tok = len(cand.token_ids)
            results.append(
                PredictionOutput(
                    text=cand.text.strip(),
                    latency_sec=per_img,
                    generated_tokens=n_tok,
                    possibly_truncated=(cand.finish_reason == "length")
                    or (n_tok >= self.max_new_tokens),
                )
            )
        return results

    def unload(self) -> None:
        self.llm = None
        self.model = None
        self.processor = None
        self.client = None
        super().unload()
