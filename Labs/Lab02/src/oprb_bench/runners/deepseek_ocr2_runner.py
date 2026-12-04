"""Model 6: DeepSeek-OCR-2 (3B MoE, End-to-End Visual Causal Flow)."""

from __future__ import annotations

import re
import tempfile
import time
from typing import List, Sequence

from PIL import Image

from ..config import get_model_spec
from .base import BaseModelRunner, PredictionOutput, _sync_cuda

# Strip trailing DeepSeek EOS / control tokens when skip_special_tokens=False (per vLLM recipe)
_DS_EOS_RE = re.compile(
    r"(?:<｜end▁of▁sentence｜>|<\|end_of_sentence\|>|<\|endoftext\|>|</s>)+\s*$"
)


def _clean_deepseek_text(text: str) -> str:
    return _DS_EOS_RE.sub("", text or "").strip()


class DeepSeekOCR2Runner(BaseModelRunner):
    """DeepSeek-OCR-2 (`deepseek-ai/DeepSeek-OCR-2`) with official vLLM NGramPerReqLogitsProcessor."""

    def __init__(
        self,
        backend: str = "auto",  # "auto" | "vllm" | "transformers"
        gpu_memory_utilization: float = 0.85,
        max_num_seqs: int = 16,
        **kwargs,
    ) -> None:
        super().__init__(spec=get_model_spec("deepseek_ocr_2"), backend=backend, **kwargs)
        self.gpu_memory_utilization = gpu_memory_utilization
        self.max_num_seqs = max_num_seqs
        self.llm = None
        self.sampling_params = None
        self.processor = None
        self.tokenizer = None
        self.model = None
        self.ngram_guard = False

    def load(self) -> None:
        model_id = self.spec.hf_or_pkg_id
        if self.backend in ("auto", "vllm"):
            try:
                from vllm import LLM, SamplingParams

                logits_processors = []
                extra_args = {}
                try:
                    from vllm.model_executor.models.deepseek_ocr import (
                        NGramPerReqLogitsProcessor,
                    )

                    logits_processors = [NGramPerReqLogitsProcessor]
                    extra_args = dict(
                        ngram_size=30,
                        window_size=90,
                        whitelist_token_ids={128821, 128822},
                    )
                except ImportError:
                    print(
                        "[WARN] NGramPerReqLogitsProcessor not found in this vLLM build; proceeding without it."
                    )

                llm_kwargs = dict(
                    model=model_id,
                    dtype="bfloat16",
                    enable_prefix_caching=False,
                    mm_processor_cache_gb=0,
                    max_num_seqs=self.max_num_seqs,
                    gpu_memory_utilization=self.gpu_memory_utilization,
                    trust_remote_code=True,
                )
                self.ngram_guard = bool(logits_processors)
                if logits_processors:
                    llm_kwargs["logits_processors"] = logits_processors

                self.llm = LLM(**llm_kwargs)
                sp_kwargs = dict(
                    temperature=0.0,
                    max_tokens=self.max_new_tokens,
                    skip_special_tokens=False,
                )
                if extra_args:
                    sp_kwargs["extra_args"] = extra_args
                self.sampling_params = SamplingParams(**sp_kwargs)
                self.backend = "vllm"
                print(f"[DeepSeek-OCR-2] Loaded {model_id} with vLLM (BF16)")
                return
            except Exception as exc:
                if self.backend == "vllm":
                    raise
                print(
                    f"[DeepSeek-OCR-2] vLLM init unavailable ({exc!r}); falling back to Transformers BF16."
                )

        # Official HF model card API for deepseek-ai/DeepSeek-OCR-2 (auto_map: AutoConfig, AutoModel)
        import torch
        from transformers import AutoModel, AutoTokenizer

        self.tokenizer = AutoTokenizer.from_pretrained(model_id, trust_remote_code=True)
        model_kwargs = dict(trust_remote_code=True, use_safetensors=True)
        try:
            self.model = AutoModel.from_pretrained(
                model_id, _attn_implementation="flash_attention_2", **model_kwargs
            )
        except Exception:
            self.model = AutoModel.from_pretrained(model_id, **model_kwargs)
        self.model = self.model.eval().cuda().to(torch.bfloat16)
        self.backend = "transformers"
        print(f"[DeepSeek-OCR-2] Loaded {model_id} with Transformers AutoModel.infer (BF16)")

    def _predict_transformers_one(self, image_path: str) -> PredictionOutput:
        _sync_cuda()
        t0 = time.perf_counter()
        with tempfile.TemporaryDirectory(prefix="ds_ocr2_") as tmp_dir:
            res = self.model.infer(
                self.tokenizer,
                prompt=self.prompt,
                image_file=image_path,
                output_path=tmp_dir,
                base_size=1024,
                image_size=768,
                crop_mode=True,
                save_results=False,
                eval_mode=True,
            )
        _sync_cuda()
        elapsed = time.perf_counter() - t0
        raw_text = "" if res is None else str(res)
        text = _clean_deepseek_text(raw_text)
        n_tok = len(self.tokenizer.encode(text, add_special_tokens=False)) if text else 0
        return PredictionOutput(
            text=text,
            latency_sec=elapsed,
            generated_tokens=n_tok,
            possibly_truncated=n_tok >= self.max_new_tokens,
        )

    def predict_one(self, image_path: str) -> PredictionOutput:
        if self.backend == "transformers":
            return self._predict_transformers_one(image_path)
        return self.predict_batch([image_path])[0]

    def predict_batch(self, image_paths: Sequence[str]) -> List[PredictionOutput]:
        if self.backend == "transformers":
            return [self._predict_transformers_one(p) for p in image_paths]

        _sync_cuda()
        t0 = time.perf_counter()
        batch_inputs = []
        for p in image_paths:
            with Image.open(p) as im:
                rgb = im.convert("RGB")
            batch_inputs.append({"prompt": self.prompt, "multi_modal_data": {"image": rgb}})

        outputs = self.llm.generate(batch_inputs, self.sampling_params, use_tqdm=False)
        _sync_cuda()
        per_img = (time.perf_counter() - t0) / max(1, len(image_paths))
        results: List[PredictionOutput] = []
        for out in outputs:
            cand = out.outputs[0]
            n_tok = len(cand.token_ids)
            results.append(
                PredictionOutput(
                    text=_clean_deepseek_text(cand.text),
                    latency_sec=per_img,
                    generated_tokens=n_tok,
                    possibly_truncated=(cand.finish_reason == "length")
                    or (n_tok >= self.max_new_tokens),
                )
            )
        return results

    def extra_config_metadata(self) -> dict:
        return {
            "ngram_repetition_guard": self.ngram_guard,
            "prompt_mode": "Free OCR (plain text, no grounding boxes)",
        }

    def unload(self) -> None:
        self.llm = None
        self.model = None
        self.processor = None
        self.tokenizer = None
        super().unload()
