#!/usr/bin/env python3
"""Unified CLI runner for all 8 OPRB benchmark models."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from oprb_bench.config import MODEL_ORDER, get_model_spec
from oprb_bench.dataset import (
    build_stratified_latency_subset,
    collect_test_pairs,
    download_oprb_test,
)
from oprb_bench.runners import create_runner


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate one lightweight OCR/VLM model on OPRB test set.")
    parser.add_argument("--model", required=True, choices=MODEL_ORDER, help="Model key from MODEL_REGISTRY.")
    parser.add_argument("--data-root", type=Path, default=Path("/tmp/oprb_test"))
    parser.add_argument("--output-root", type=Path, default=ROOT / "results")
    parser.add_argument("--max-samples-per-category", type=int, default=None, help="Set e.g. 5 for smoke test; omit for ALL 9,000.")
    parser.add_argument("--batch-size", type=int, default=None, help="Batch size for throughput run.")
    parser.add_argument("--backend", type=str, default="auto", help="Model backend override (auto|vllm|transformers|vllm-server).")
    parser.add_argument("--server-url", type=str, default=None, help="Optional vLLM OpenAI server URL.")
    parser.add_argument("--max-new-tokens", type=int, default=None)
    parser.add_argument("--max-image-pixels", type=int, default=None)
    parser.add_argument("--prompt", type=str, default=None)
    parser.add_argument("--load-in-4bit", action="store_true", help="Only for Qwen Transformers 4-bit ablation.")
    parser.add_argument("--run-latency-bench", action="store_true", help="Also run standardized batch=1 latency & VRAM bench on shared subset.")
    parser.add_argument("--force-latency-bench", action="store_true", help="Re-run latency bench even if latency_benchmark.json already exists.")
    parser.add_argument("--latency-subset-file", type=Path, default=ROOT / "results" / "dataset_stats" / "latency_subset.json")
    parser.add_argument("--latency-subset-size", type=int, default=300)
    parser.add_argument("--hf-backup-repo", type=str, default=None, help="Optional private HF dataset repo for checkpoint backup on molab.")
    parser.add_argument("--hf-backup-every", type=int, default=500)
    parser.add_argument("--skip-download", action="store_true")
    parser.add_argument("--no-zip", action="store_true")
    parser.add_argument("--no-per-image-csv", action="store_true", help="Skip duplicate per_image_results.csv (keeps JSONL + summary CSVs; saves ~360MB on molab).")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    spec = get_model_spec(args.model)
    if not args.skip_download:
        download_oprb_test(args.data_root)

    pairs = collect_test_pairs(
        args.data_root,
        max_samples_per_category=args.max_samples_per_category,
        random_seed=args.seed,
    )

    # Smart defaults for batch size on RTX Pro 6000 (96 GB VRAM) / multi-core CPU
    default_batches = {
        "tesseract": 32,
        "ppocr_v5": 1,
        "surya": 8,
        "paddleocr_vl_1_6": 1,
        "glm_ocr": 32,
        "deepseek_ocr_2": 16,
        "qwen2_5_vl_3b": 24,
        "qwen3_vl_4b": 24,
    }
    batch_size = args.batch_size if args.batch_size is not None else default_batches[args.model]

    runner_kwargs = {}
    if args.max_new_tokens is not None:
        runner_kwargs["max_new_tokens"] = args.max_new_tokens
    if args.max_image_pixels is not None:
        runner_kwargs["max_image_pixels"] = args.max_image_pixels
    if args.prompt is not None:
        runner_kwargs["prompt"] = args.prompt

    if args.model in ("glm_ocr", "deepseek_ocr_2", "qwen2_5_vl_3b", "qwen3_vl_4b"):
        runner_kwargs["backend"] = args.backend
    if args.model in ("qwen2_5_vl_3b", "qwen3_vl_4b") and args.load_in_4bit:
        runner_kwargs["load_in_4bit"] = True
    if args.model == "glm_ocr" and args.server_url:
        runner_kwargs["server_url"] = args.server_url
    if args.model == "paddleocr_vl_1_6" and args.server_url:
        runner_kwargs["vl_rec_backend"] = "vllm-server"
        runner_kwargs["vl_rec_server_url"] = args.server_url

    latency_samples = None
    if args.run_latency_bench:
        pair_map = {p["sample_id"]: p for p in pairs}
        if args.latency_subset_file.exists():
            subset_ids = json.loads(args.latency_subset_file.read_text(encoding="utf-8"))
            latency_samples = [pair_map[sid] for sid in subset_ids if sid in pair_map]
        # The shared subset is drawn from all 9,000 pages: on a sampled run (smoke test) only a
        # chance 0-2 of its pages overlap the evaluated ones. Rebuild unless it is fully usable.
        target_n = min(args.latency_subset_size, len(pairs))
        if not latency_samples or len(latency_samples) < target_n:
            subset_ids = build_stratified_latency_subset(
                pairs, total_samples=min(args.latency_subset_size, len(pairs)), seed=args.seed
            )
            latency_samples = [pair_map[sid] for sid in subset_ids]

    runner = create_runner(args.model, **runner_kwargs)
    model_out = args.output_root / spec.key
    try:
        df = runner.run_evaluation(
            samples=pairs,
            output_dir=model_out,
            batch_size=batch_size,
            hf_backup_repo=args.hf_backup_repo,
            hf_backup_every=args.hf_backup_every,
            export_zip=not args.no_zip,
            write_per_image_csv=not args.no_per_image_csv,
            latency_samples=latency_samples,
            force_latency_bench=args.force_latency_bench,
        )
        if df.empty or "status" not in df.columns or "cer" not in df.columns:
            raise SystemExit(
                f"[FAILED] {spec.display_name}: no page was scored successfully (see errors above)."
            )
        ok = df.loc[df["status"] == "ok"]
        print(
            f"[DONE] {spec.display_name}: ok={len(ok)}/{len(df)}, "
            f"CER={ok['cer'].mean():.4f}, WER={ok['wer'].mean():.4f}, "
            f"F1={ok['token_f1'].mean():.4f}, Plain-F1={ok['plain_token_f1'].mean():.4f}"
        )
    finally:
        runner.unload()


if __name__ == "__main__":
    main()
