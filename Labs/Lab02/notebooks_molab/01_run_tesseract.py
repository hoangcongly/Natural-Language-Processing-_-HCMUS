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
#   "pytesseract>=0.3.13",
# ]
# ///

import marimo

__generated_with = "0.13.0"
app = marimo.App(width="medium")


@app.cell
def _():
    import json
    import shutil
    import subprocess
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

    if shutil.which("tesseract") is None:
        subprocess.run(["bash", "-lc", "apt-get update -qq && apt-get install -y -qq tesseract-ocr"], check=False)

    mo.md("# Lab 02 — Model 1: Tesseract 5 (Classical LSTM Baseline)")
    return Path, cwd, json, mo


@app.cell
def _(mo):
    max_samples_ui = mo.ui.number(value=0, start=0, stop=6000, step=5, label="Max samples per category (0 = ALL 9,000)")
    batch_ui = mo.ui.number(value=32, start=1, stop=128, step=4, label="CPU batch chunk size")
    bench_ui = mo.ui.switch(value=True, label="Run standardized batch=1 latency bench (300 pages)")
    hf_repo_ui = mo.ui.text(value="", label="Optional private HF dataset repo for backup")
    run_btn = mo.ui.run_button(label="Run Tesseract 5 Evaluation")
    mo.vstack([max_samples_ui, batch_ui, bench_ui, hf_repo_ui, run_btn])
    return batch_ui, bench_ui, hf_repo_ui, max_samples_ui, run_btn


@app.cell
def _(Path, batch_ui, bench_ui, cwd, hf_repo_ui, json, max_samples_ui, mo, run_btn):
    mo.stop(not run_btn.value, mo.md("Click **Run Tesseract 5 Evaluation** to start."))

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

    runner = create_runner("tesseract")
    out_dir = cwd / "results" / "tesseract"
    df = runner.run_evaluation(
        samples=pairs,
        output_dir=out_dir,
        batch_size=int(batch_ui.value),
        hf_backup_repo=hf_repo_ui.value.strip() or None,
        latency_samples=latency_samples,
    )
    ok = df.loc[df["status"] == "ok"]
    mo.md(
        f"**Tesseract 5 Finished!** ok={len(ok)}/{len(df)} · "
        f"CER={ok['cer'].mean():.4f} · WER={ok['wer'].mean():.4f} · "
        f"Token F1={ok['token_f1'].mean():.4f} · Saved to `{out_dir}`"
    )
    return


if __name__ == "__main__":
    app.run()
