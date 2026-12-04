"""Models 7 & 8: Qwen2.5-VL-3B-Instruct (Reference Baseline) and Qwen3-VL-4B-Instruct."""

from __future__ import annotations

import math
import time
from typing import List, Sequence

from PIL import Image

from ..config import get_model_spec
from .base import BaseModelRunner, PredictionOutput, _sync_cuda


def _load_rgb_capped(image_path: str, max_pixels: int) -> Image.Image:
    """Open RGB image and cap pixel count to max_pixels while preserving aspect ratio."""
    with Image.open(image_path) as im:
        rgb = im.convert("RGB")
    if max_pixels > 0:
        w, h = rgb.size
        if w * h > max_pixels:
            scale = math.sqrt(max_pixels / float(w * h))
            nw = max(28, int(w * scale))
            nh = max(28, int(h * scale))
            rgb = rgb.resize((nw, nh), Image.BICUBIC)
    return rgb


class QwenVLRunner(BaseModelRunner):
    """Unified runner for Qwen2.5-VL-3B-Instruct and Qwen3-VL-4B-Instruct (vLLM or Transformers)."""

    def __init__(
        self,
        model_key: str,  # "qwen2_5_vl_3b" | "qwen3_vl_4b"
        backend: str = "auto",  # "auto" | "vllm" | "transformers"
        load_in_4bit: bool = False,
        gpu_memory_utilization: float = 0.85,
        max_num_seqs: int = 24,
        max_model_len: int = 8192,
        **kwargs,
    ) -> None:
        if model_key not in ("qwen2_5_vl_3b", "qwen3_vl_4b"):
            raise ValueError(f"QwenVLRunner expects qwen2_5_vl_3b or qwen3_vl_4b, got {model_key}")
        super().__init__(spec=get_model_spec(model_key), backend=backend, **kwargs)
        self.load_in_4bit = load_in_4bit
        self.gpu_memory_utilization = gpu_memory_utilization
        self.max_num_seqs = max_num_seqs
        self.max_model_len = max_model_len
        self.llm = None
        self.sampling_params = None
        self.prompt_text = None
        self.processor = None
        self.model = None

    def load(self) -> None:
        model_id = self.spec.hf_or_pkg_id
        if self.backend in ("auto", "vllm") and not self.load_in_4bit:
            try:
                from vllm import LLM, SamplingParams

                llm_kwargs = dict(
                    model=model_id,
                    dtype="bfloat16",
                    trust_remote_code=True,
                    limit_mm_per_prompt={"image": 1},
                    max_num_seqs=self.max_num_seqs,
                    max_model_len=self.max_model_len,
                    gpu_memory_utilization=self.gpu_memory_utilization,
                )
                if self.max_image_pixels > 0:
                    llm_kwargs["mm_processor_kwargs"] = {
                        "min_pixels": 256 * 28 * 28,
                        "max_pixels": self.max_image_pixels,
                    }
                try:
                    self.llm = LLM(**llm_kwargs)
                except TypeError:
                    llm_kwargs.pop("mm_processor_kwargs", None)
                    self.llm = LLM(**llm_kwargs)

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
                    prompt_text = self.llm.get_tokenizer().apply_chat_template(
                        messages, tokenize=False, add_generation_prompt=True
                    )
                if "<|image_pad|>" not in prompt_text:
                    # Verified Qwen2.5-VL / Qwen3-VL chat template fallback
                    prompt_text = (
                        "<|im_start|>system\nYou are a helpful assistant.<|im_end|>\n"
                        "<|im_start|>user\n<|vision_start|><|image_pad|><|vision_end|>"
                        f"{self.prompt}<|im_end|>\n<|im_start|>assistant\n"
                    )
                self.prompt_text = prompt_text
                self.sampling_params = SamplingParams(
                    temperature=0.0,
                    max_tokens=self.max_new_tokens,
                )
                self.backend = "vllm"
                print(f"[{self.spec.short_name}] Loaded {model_id} with vLLM (BF16)")
                return
            except Exception as exc:
                if self.backend == "vllm":
                    raise
                print(
                    f"[{self.spec.short_name}] vLLM init unavailable ({exc!r}); falling back to Transformers."
                )

        # Transformers backend (BF16 by default, or NF4 4-bit if load_in_4bit=True)
        import torch
        from transformers import AutoModelForImageTextToText, AutoProcessor

        proc_kwargs = {"trust_remote_code": True}
        if self.max_image_pixels > 0:
            proc_kwargs["min_pixels"] = 256 * 28 * 28
            proc_kwargs["max_pixels"] = self.max_image_pixels
        self.processor = AutoProcessor.from_pretrained(model_id, **proc_kwargs)

        model_kwargs = {
            "device_map": "auto",
            "attn_implementation": "sdpa",
            "trust_remote_code": True,
        }
        if self.load_in_4bit:
            from transformers import BitsAndBytesConfig

            model_kwargs["quantization_config"] = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_quant_type="nf4",
                bnb_4bit_use_double_quant=True,
                bnb_4bit_compute_dtype=torch.float16,
            )
            model_kwargs["torch_dtype"] = torch.float16
        else:
            model_kwargs["torch_dtype"] = torch.bfloat16

        try:
            self.model = AutoModelForImageTextToText.from_pretrained(model_id, **model_kwargs)
        except Exception:
            from transformers import Qwen2_5_VLForConditionalGeneration

            self.model = Qwen2_5_VLForConditionalGeneration.from_pretrained(
                model_id, **model_kwargs
            )
        self.model.eval()
        self.backend = "transformers-4bit" if self.load_in_4bit else "transformers-bf16"
        print(f"[{self.spec.short_name}] Loaded {model_id} ({self.backend})")

    def _predict_transformers_one(self, image_path: str) -> PredictionOutput:
        import torch

        _sync_cuda()
        t0 = time.perf_counter()
        image = _load_rgb_capped(image_path, self.max_image_pixels)
        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "image"},
                    {"type": "text", "text": self.prompt},
                ],
            }
        ]
        prompt_text = self.processor.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
        inputs = self.processor(
            text=[prompt_text], images=[image], padding=True, return_tensors="pt"
        ).to(self.model.device)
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
        del inputs, out_ids, new_ids
        return PredictionOutput(
            text=text,
            latency_sec=elapsed,
            generated_tokens=n_tok,
            possibly_truncated=n_tok >= self.max_new_tokens,
        )

    def predict_one(self, image_path: str) -> PredictionOutput:
        if self.backend != "vllm":
            return self._predict_transformers_one(image_path)
        return self.predict_batch([image_path])[0]

    def predict_batch(self, image_paths: Sequence[str]) -> List[PredictionOutput]:
        if self.backend != "vllm":
            return [self._predict_transformers_one(p) for p in image_paths]

        _sync_cuda()
        t0 = time.perf_counter()
        batch_inputs = [
            {
                "prompt": self.prompt_text,
                "multi_modal_data": {
                    "image": _load_rgb_capped(p, self.max_image_pixels)
                },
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
        super().unload()

    def extra_config_metadata(self) -> dict:
        return {
            "load_in_4bit": self.load_in_4bit,
            "precision": "NF4 4-bit" if self.load_in_4bit else "BF16",
        }
