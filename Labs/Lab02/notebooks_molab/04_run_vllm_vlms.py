# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "marimo>=0.13.0",
#   "huggingface_hub>=0.30.0",
#   "jiwer>=3.0.0",
#   "pandas>=2.0.0",
#   "numpy>=1.26.0",
#   "Pillow>=10.0.0",
#   "tqdm>=4.66.0",
#   "vllm>=0.10.0",
#   "transformers>=4.53.0",
#   "accelerate>=1.0.0",
#   "qwen-vl-utils>=0.0.10",
# ]
# ///

import marimo

__generated_with = "0.13.0"
app = marimo.App(width="medium")


@app.cell
def _():
    import json
    import os
    import sys
    import zipfile
    from pathlib import Path

    import marimo as mo
    import torch

    # Keep HF model weights cache in /tmp scratch disk on molab (>1GB persistence limit)
    os.environ.setdefault("HF_HOME", "/tmp/hf_cache")

    cwd = Path.cwd()
    zip_bundle = cwd / "oprb_lab02_code.zip"
    if zip_bundle.exists() and not (cwd / "src" / "oprb_bench").exists():
        with zipfile.ZipFile(zip_bundle, "r") as zf:
            zf.extractall(cwd)

    for candidate in (cwd / "src", cwd.parent / "src"):
        if (candidate / "oprb_bench").exists() and str(candidate) not in sys.path:
            sys.path.insert(0, str(candidate))

    gpu_label = torch.cuda.get_device_name(0) if torch.cuda.is_available() else "NO CUDA GPU!"
    mo.md(
        f"""
        # Lab 02 — vLLM GPU Suite: Models 5, 6, 7, 8
        Runs **GLM-OCR (0.9B)**, **DeepSeek-OCR-2 (3B)**, **Qwen2.5-VL-3B-Instruct**, and **Qwen3-VL-4B-Instruct**
        in full **BF16** precision with continuous batching + atomic JSONL checkpointing.

        **Detected GPU:** `{gpu_label}`
        """
    )
    return Path, cwd, json, mo


@app.cell
def _(mo):
    model_ui = mo.ui.dropdown(
        options=["qwen2_5_vl_3b", "qwen3_vl_4b", "deepseek_ocr_2", "glm_ocr"],
        value="qwen2_5_vl_3b",
        label="Select VLM to evaluate",
    )
    backend_ui = mo.ui.dropdown(
        options=["auto", "vllm", "transformers"],
        value="auto",
        label="Inference backend (auto tries vLLM BF16, falls back to Transformers BF16)",
    )
    max_samples_ui = mo.ui.number(value=0, start=0, stop=6000, step=5, label="Max samples/category (0 = ALL 9,000; try 5 first!)")
    batch_ui = mo.ui.number(value=24, start=1, stop=64, step=4, label="vLLM chunk batch size")
    bench_ui = mo.ui.switch(value=True, label="Run standardized batch=1 latency & Peak VRAM bench (300 pages)")
    hf_repo_ui = mo.ui.text(value="", label="Optional private HF dataset repo for backup (recommended on molab!)")
    run_btn = mo.ui.run_button(label="Run Selected VLM Evaluation")
    mo.vstack([model_ui, backend_ui, max_samples_ui, batch_ui, bench_ui, hf_repo_ui, run_btn])
    return backend_ui, batch_ui, bench_ui, hf_repo_ui, max_samples_ui, model_ui, run_btn


@app.cell
def _(Path, backend_ui, batch_ui, bench_ui, cwd, hf_repo_ui, json, max_samples_ui, mo, model_ui, run_btn):
    mo.stop(not run_btn.value, mo.md("Pick a VLM and click **Run Selected VLM Evaluation**."))

    from oprb_bench.dataset import (
        build_stratified_latency_subset,
        collect_test_pairs,
        download_oprb_test,
    )
    from oprb_bench.runners import create_runner

    data_root = Path("/tmp/oprb_test")
    download_oprb_test(data_root)
    max_n = int(max_samples_ui.value) if int(max_samples_ui.value) > 0 else None
    pairs = collect_test_pairs(data_root, max_samples_per_category=max_n, random_seed=42)

    latency_samples = None
    if bench_ui.value:
        pair_map = {p["sample_id"]: p for p in pairs}
        subset_file = cwd / "results" / "dataset_stats" / "latency_subset.json"
        ids = (
            json.loads(subset_file.read_text(encoding="utf-8"))
            if subset_file.exists()
            else build_stratified_latency_subset(pairs, total_samples=min(300, len(pairs)), seed=42)
        )
        latency_samples = [pair_map[i] for i in ids if i in pair_map]

    model_key = model_ui.value
    runner = create_runner(model_key, backend=backend_ui.value)
    out_dir = cwd / "results" / model_key
    try:
        df = runner.run_evaluation(
            samples=pairs,
            output_dir=out_dir,
            batch_size=int(batch_ui.value),
            hf_backup_repo=hf_repo_ui.value.strip() or None,
            latency_samples=latency_samples,
        )
    finally:
        runner.unload()

    ok = df.loc[df["status"] == "ok"]
    mo.md(
        f"**{model_key} Finished!** ok={len(ok)}/{len(df)} · "
        f"Raw CER={ok['cer'].mean():.4f} · Raw WER={ok['wer'].mean():.4f} · "
        f"Raw F1={ok['token_f1'].mean():.4f} · Plain F1={ok['plain_token_f1'].mean():.4f} · "
        f"Truncated={int(ok['possibly_truncated'].sum())} · Saved to `{out_dir}`"
    )
    return


if __name__ == "__main__":
    app.run()
