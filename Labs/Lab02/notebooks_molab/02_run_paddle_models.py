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
#   "safetensors>=0.4.5",
#   "paddleocr[doc-parser]>=3.6.0",
# ]
# ///

import marimo

__generated_with = "0.13.0"
app = marimo.App(width="medium")


@app.cell
def _():
    import json
    import sys
    import zipfile
    from pathlib import Path

    import marimo as mo

    cwd = Path.cwd()
    zip_bundle = cwd / "oprb_lab02_code.zip"
    if zip_bundle.exists() and not (cwd / "src" / "oprb_bench").exists():
        with zipfile.ZipFile(zip_bundle, "r") as zf:
            zf.extractall(cwd)

    for candidate in (cwd / "src", cwd.parent / "src"):
        if (candidate / "oprb_bench").exists() and str(candidate) not in sys.path:
            sys.path.insert(0, str(candidate))

    mo.md(
        """
        # Lab 02 — Paddle Suite: Model 2 (`PP-OCRv5`) & Model 4 (`PaddleOCR-VL-1.6`)
        **Attach NVIDIA RTX Pro 6000 GPU in molab before running.**
        Make sure `paddlepaddle-gpu` matching your CUDA version is installed if Paddle detects CPU only.
        """
    )
    return Path, cwd, json, mo


@app.cell
def _(mo):
    model_ui = mo.ui.dropdown(
        options=["ppocr_v5", "paddleocr_vl_1_6"],
        value="ppocr_v5",
        label="Select Paddle model to run",
    )
    max_samples_ui = mo.ui.number(value=0, start=0, stop=6000, step=5, label="Max samples/category (0 = ALL 9,000)")
    bench_ui = mo.ui.switch(value=True, label="Run standardized batch=1 latency & Peak VRAM bench (300 pages)")
    hf_repo_ui = mo.ui.text(value="", label="Optional private HF dataset repo for checkpoint backup")
    run_btn = mo.ui.run_button(label="Run Selected Paddle Model")
    mo.vstack([model_ui, max_samples_ui, bench_ui, hf_repo_ui, run_btn])
    return bench_ui, hf_repo_ui, max_samples_ui, model_ui, run_btn


@app.cell
def _(Path, bench_ui, cwd, hf_repo_ui, json, max_samples_ui, mo, model_ui, run_btn):
    mo.stop(not run_btn.value, mo.md("Select a model and click **Run Selected Paddle Model**."))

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
    runner = create_runner(model_key)
    out_dir = cwd / "results" / model_key
    try:
        df = runner.run_evaluation(
            samples=pairs,
            output_dir=out_dir,
            batch_size=1,
            hf_backup_repo=hf_repo_ui.value.strip() or None,
            latency_samples=latency_samples,
        )
    finally:
        runner.unload()

    ok = df.loc[df["status"] == "ok"]
    mo.md(
        f"**{model_key} Finished!** ok={len(ok)}/{len(df)} · "
        f"Raw CER={ok['cer'].mean():.4f} · Raw F1={ok['token_f1'].mean():.4f} · "
        f"Plain F1={ok['plain_token_f1'].mean():.4f} · Saved to `{out_dir}`"
    )
    return


if __name__ == "__main__":
    app.run()
