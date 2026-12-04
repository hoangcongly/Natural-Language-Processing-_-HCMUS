"""Base runner with resumable JSONL checkpointing, batching, and standardized latency benchmarking."""

from __future__ import annotations

import gc
import json
import platform
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Sequence

import numpy as np
import pandas as pd
from tqdm.auto import tqdm

from ..config import ModelSpec
from ..io_utils import (
    JsonlCheckpointWriter,
    deduplicate_records,
    export_model_bundle,
    load_completed_ids,
    load_jsonl,
)
from ..metrics import compute_dual_metrics, read_gt_tokens


@dataclass
class PredictionOutput:
    text: str
    latency_sec: float
    generated_tokens: int = 0
    possibly_truncated: bool = False


def _sync_cuda() -> None:
    try:
        import torch

        if torch.cuda.is_available():
            torch.cuda.synchronize()
    except ImportError:
        pass


def _get_gpu_info() -> Dict[str, object]:
    info: Dict[str, object] = {
        "platform": platform.platform(),
        "python": platform.python_version(),
        "gpu_name": "CPU",
        "cuda_version": None,
        "torch_version": None,
    }
    try:
        import torch

        info["torch_version"] = torch.__version__
        info["cuda_version"] = torch.version.cuda
        if torch.cuda.is_available():
            info["gpu_name"] = torch.cuda.get_device_name(0)
            props = torch.cuda.get_device_properties(0)
            info["gpu_total_vram_gib"] = round(props.total_memory / (2**30), 2)
    except ImportError:
        pass
    return info


def _get_peak_vram_gib() -> Optional[float]:
    try:
        import torch

        if torch.cuda.is_available():
            alloc = torch.cuda.max_memory_allocated() / (2**30)
            if alloc > 0.05:
                return round(float(alloc), 3)
    except Exception:
        pass
    # Fallback via nvidia-smi (useful when PaddlePaddle or vLLM subprocess holds GPU memory)
    try:
        import subprocess

        out = subprocess.check_output(
            [
                "nvidia-smi",
                "--query-gpu=memory.used",
                "--format=csv,noheader,nounits",
            ],
            text=True,
            timeout=5,
        ).strip()
        first_mib = float(out.splitlines()[0].strip())
        return round(first_mib / 1024.0, 3)
    except Exception:
        return None


def _latency_bench_matches(latency_file: Path, latency_samples: Optional[Sequence[dict]]) -> bool:
    """True if an existing latency_benchmark.json was measured on the same number of pages."""
    if not latency_samples or not latency_file.exists():
        return False
    try:
        prev = json.loads(latency_file.read_text(encoding="utf-8"))
        return int(prev.get("n_bench_samples", -1)) == len(latency_samples) and int(prev.get("n_success", 0)) > 0
    except Exception:
        return False


class BaseModelRunner(ABC):
    """Abstract base class shared by all 8 OCR & VLM runners."""

    def __init__(
        self,
        spec: ModelSpec,
        max_new_tokens: Optional[int] = None,
        max_image_pixels: Optional[int] = None,
        prompt: Optional[str] = None,
        backend: str = "auto",
    ) -> None:
        self.spec = spec
        self.max_new_tokens = (
            max_new_tokens if max_new_tokens is not None else spec.default_max_tokens
        )
        self.max_image_pixels = (
            max_image_pixels
            if max_image_pixels is not None
            else spec.default_max_image_pixels
        )
        self.prompt = prompt if prompt is not None else spec.default_prompt
        self.backend = backend
        self.loaded = False

    @abstractmethod
    def load(self) -> None:
        """Load pretrained weights onto GPU/CPU (never fine-tune)."""

    @abstractmethod
    def predict_one(self, image_path: str) -> PredictionOutput:
        """Run single-image (batch=1) inference on an occluded test page."""

    def predict_batch(self, image_paths: Sequence[str]) -> List[PredictionOutput]:
        """Default batch execution falls back to sequential predict_one."""
        return [self.predict_one(p) for p in image_paths]

    def unload(self) -> None:
        """Release model memory cleanly between runs."""
        self.loaded = False
        gc.collect()
        try:
            import torch

            if torch.cuda.is_available():
                torch.cuda.empty_cache()
        except ImportError:
            pass

    def extra_config_metadata(self) -> dict:
        return {}

    def measure_peak_vram_gib(self) -> Optional[float]:
        """Peak VRAM attributable to this model, or None when it cannot be measured faithfully.

        vLLM (offline engine or OpenAI server) pre-allocates gpu_memory_utilization x total VRAM
        for its KV-cache pool inside a separate engine process, so neither torch counters nor
        nvidia-smi reflect what the model needs (both would report ~80 GB on a 96 GB card).
        Report None instead; the analysis characterizes memory by parameter count / weight size.
        """
        if "vllm" in str(self.backend).lower():
            return None
        return _get_peak_vram_gib()

    def vram_measurement_method(self) -> str:
        if "vllm" in str(self.backend).lower():
            return "not measured (vLLM pre-allocates a fixed KV-cache pool)"
        try:
            import torch

            if torch.cuda.is_available():
                return "torch.cuda.max_memory_allocated (fallback: nvidia-smi memory.used)"
        except ImportError:
            pass
        return "nvidia-smi device memory.used"

    def benchmark_single_image_latency(
        self,
        samples: Sequence[dict],
        output_path: Optional[Path] = None,
        warmup: int = 3,
    ) -> dict:
        """Measure standardized batch=1 latency & Peak VRAM on the shared stratified subset."""
        if not self.loaded:
            self.load()
            self.loaded = True

        try:
            import torch

            if torch.cuda.is_available():
                torch.cuda.reset_peak_memory_stats()
        except ImportError:
            pass

        warmup_samples = list(samples[: min(warmup, len(samples))])
        for s in warmup_samples:
            try:
                self.predict_one(s["image_path"])
            except Exception:
                pass

        latencies: List[float] = []
        gen_tokens: List[int] = []
        errors = 0
        for s in tqdm(
            samples,
            desc=f"[{self.spec.short_name}] Latency bench (batch=1)",
            leave=True,
        ):
            try:
                _sync_cuda()
                t0 = time.perf_counter()
                out = self.predict_one(s["image_path"])
                _sync_cuda()
                elapsed = time.perf_counter() - t0
                latencies.append(float(elapsed))
                gen_tokens.append(int(out.generated_tokens))
            except Exception as exc:
                errors += 1
                print(f"[WARN] Latency bench error on {s['sample_id']}: {exc!r}")

        arr = np.array(latencies, dtype=float) if latencies else np.array([0.0])
        bench = {
            "model_key": self.spec.key,
            "model_name": self.spec.display_name,
            "backend": self.backend,
            "n_bench_samples": int(len(samples)),
            "n_success": int(len(latencies)),
            "n_errors": int(errors),
            "warmup": int(len(warmup_samples)),
            "batch_size": 1,
            "single_img_latency_mean_sec": float(np.mean(arr)),
            "single_img_latency_std_sec": float(np.std(arr)),
            "single_img_latency_median_sec": float(np.median(arr)),
            "single_img_latency_p95_sec": float(np.percentile(arr, 95)),
            "mean_generated_tokens": float(np.mean(gen_tokens)) if gen_tokens else 0.0,
            "peak_vram_gib": self.measure_peak_vram_gib(),
            "vram_measurement": self.vram_measurement_method(),
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            **_get_gpu_info(),
        }
        if output_path is not None:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(json.dumps(bench, indent=2), encoding="utf-8")
        return bench

    def run_evaluation(
        self,
        samples: Sequence[dict],
        output_dir: Path,
        batch_size: int = 1,
        normalize_case: bool = True,
        retry_errors: bool = True,
        hf_backup_repo: Optional[str] = None,
        hf_backup_every: int = 500,
        export_zip: bool = True,
        write_per_image_csv: bool = True,
        latency_samples: Optional[Sequence[dict]] = None,
        force_latency_bench: bool = False,
    ) -> pd.DataFrame:
        """Run resumable full-set evaluation with atomic JSONL checkpoints and optional latency bench."""
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        jsonl_path = output_dir / "per_image_results.jsonl"
        latency_file = output_dir / "latency_benchmark.json"

        completed = load_completed_ids(jsonl_path, retry_errors=retry_errors)
        remaining = [s for s in samples if s["sample_id"] not in completed]
        reusable_latency = _latency_bench_matches(latency_file, latency_samples)
        need_latency = bool(latency_samples) and (force_latency_bench or not reusable_latency)
        print(
            f"[{self.spec.short_name}] Total={len(samples):,}, "
            f"Already done={len(completed):,}, Remaining={len(remaining):,}, "
            f"Latency bench={'run' if need_latency else ('reuse' if reusable_latency else 'skip')}"
        )

        wall_start = time.perf_counter()
        if remaining or need_latency:
            if not self.loaded:
                self.load()
                self.loaded = True

        if remaining:
            with JsonlCheckpointWriter(
                jsonl_path=jsonl_path,
                hf_backup_repo=hf_backup_repo,
                hf_backup_every=hf_backup_every,
            ) as writer:
                pbar = tqdm(
                    total=len(remaining),
                    desc=f"[{self.spec.short_name}] OPRB evaluation",
                )
                for start_idx in range(0, len(remaining), max(1, batch_size)):
                    chunk = remaining[start_idx : start_idx + max(1, batch_size)]
                    records_to_write: List[dict] = []
                    if len(chunk) > 1:
                        try:
                            outputs = self.predict_batch([s["image_path"] for s in chunk])
                            if len(outputs) != len(chunk):
                                raise RuntimeError(
                                    f"Batch output mismatch: expected {len(chunk)}, got {len(outputs)}"
                                )
                            for sample, out in zip(chunk, outputs):
                                records_to_write.append(
                                    self._score_record(sample, out, normalize_case)
                                )
                        except Exception as batch_exc:
                            print(
                                f"[WARN] Batch failed ({batch_exc!r}); falling back to per-image for {len(chunk)} samples"
                            )
                            for sample in chunk:
                                records_to_write.append(
                                    self._run_single_safe(sample, normalize_case)
                                )
                    else:
                        records_to_write.append(
                            self._run_single_safe(chunk[0], normalize_case)
                        )

                    writer.append_many(records_to_write)
                    pbar.update(len(chunk))
                pbar.close()

        wall_elapsed = time.perf_counter() - wall_start
        throughput = (len(remaining) / wall_elapsed) if (remaining and wall_elapsed > 0) else None
        prev_cfg: dict = {}
        prev_cfg_path = output_dir / "run_config.json"
        if prev_cfg_path.exists():
            try:
                prev_cfg = json.loads(prev_cfg_path.read_text(encoding="utf-8"))
            except Exception:
                prev_cfg = {}
        if throughput is None:
            throughput = prev_cfg.get("throughput_pages_per_sec")
        # Model never loaded in this process (pure resume): keep the earlier VRAM reading
        peak_vram_now = self.measure_peak_vram_gib() if self.loaded else prev_cfg.get("peak_vram_gib")

        latency_bench = None
        if need_latency and latency_samples:
            latency_bench = self.benchmark_single_image_latency(
                latency_samples, output_path=latency_file
            )
        elif latency_file.exists():
            latency_bench = json.loads(latency_file.read_text(encoding="utf-8"))

        # Load deduplicated full results for export
        sample_id_set = {s["sample_id"] for s in samples}
        all_rows = [
            r
            for r in deduplicate_records(load_jsonl(jsonl_path))
            if r.get("sample_id") in sample_id_set
        ]
        results_df = pd.DataFrame(all_rows)
        ok = results_df.loc[results_df["status"] == "ok"] if len(results_df) else results_df

        overall = {}
        if len(ok):
            for col in (
                "cer",
                "wer",
                "token_precision",
                "token_recall",
                "token_f1",
                "plain_cer",
                "plain_wer",
                "plain_token_precision",
                "plain_token_recall",
                "plain_token_f1",
                "latency_sec",
            ):
                if col in ok.columns:
                    overall[f"mean_{col}"] = float(ok[col].mean())
            overall["median_cer"] = float(ok["cer"].median())
            overall["median_wer"] = float(ok["wer"].median())
            overall["n_success"] = int(len(ok))
            overall["n_errors"] = int(len(results_df) - len(ok))
            overall["n_possibly_truncated"] = int(ok["possibly_truncated"].sum())

        run_config = {
            "model_spec": self.spec.to_dict(),
            "backend": self.backend,
            "no_finetuning": True,
            "normalize_case": normalize_case,
            "batch_size": batch_size,
            "max_new_tokens": self.max_new_tokens,
            "max_image_pixels": self.max_image_pixels,
            "prompt": self.prompt,
            "n_requested": int(len(samples)),
            "throughput_pages_per_sec": throughput,
            "peak_vram_gib": peak_vram_now,
            "vram_measurement": self.vram_measurement_method(),
            "latency_benchmark": latency_bench,
            "overall_metrics": overall,
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            **_get_gpu_info(),
            **self.extra_config_metadata(),
        }
        if not self.loaded and prev_cfg:
            # Pure resume: this process never loaded the model, so backend-dependent fields
            # (resolved backend, VRAM method, runner metadata) must come from the run that did.
            for key in ("backend", "vram_measurement", *self.extra_config_metadata().keys()):
                if key in prev_cfg:
                    run_config[key] = prev_cfg[key]
        export_model_bundle(
            output_dir,
            results_df,
            run_config,
            make_zip=export_zip,
            write_per_image_csv=write_per_image_csv,
        )
        return results_df

    def _run_single_safe(self, sample: dict, normalize_case: bool) -> dict:
        try:
            out = self.predict_one(sample["image_path"])
            return self._score_record(sample, out, normalize_case)
        except Exception as exc:
            print(f"[ERROR] {self.spec.short_name} failed on {sample['sample_id']}: {exc!r}")
            rec = dict(sample)
            rec.update(
                {
                    "model_key": self.spec.key,
                    "model_id": self.spec.hf_or_pkg_id,
                    "status": "error",
                    "error": repr(exc),
                    "prediction": "",
                    "ground_truth": "",
                    "latency_sec": None,
                    "generated_tokens": 0,
                    "possibly_truncated": False,
                }
            )
            return rec

    def _score_record(
        self,
        sample: dict,
        out: PredictionOutput,
        normalize_case: bool,
    ) -> dict:
        ground_truth = " ".join(read_gt_tokens(sample["gt_path"]))
        metrics = compute_dual_metrics(
            ground_truth=ground_truth,
            prediction=out.text,
            normalize_case=normalize_case,
        )
        rec = dict(sample)
        rec.update(
            {
                "model_key": self.spec.key,
                "model_id": self.spec.hf_or_pkg_id,
                "status": "ok",
                "error": "",
                "prediction": out.text,
                "ground_truth": ground_truth,
                "latency_sec": float(out.latency_sec),
                "generated_tokens": int(out.generated_tokens),
                "possibly_truncated": bool(out.possibly_truncated),
                **metrics,
            }
        )
        return rec
