# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "marimo>=0.13.0",
#   "huggingface_hub>=0.30.0",
#   "pandas>=2.0.0",
# ]
# ///

import marimo

__generated_with = "0.13.0"
app = marimo.App(width="medium")


@app.cell
def _():
    import json
    import os
    import subprocess
    import sys
    from pathlib import Path

    import marimo as mo
    import pandas as pd

    REPO_URL = "https://github.com/hoangcongly/Natural-Language-Processing-_-HCMUS.git"
    CLONE_DIR = Path("/tmp/nlp_hcmus_repo")
    LAB_DIR = CLONE_DIR / "Labs" / "Lab02"
    OUT_ROOT = Path.cwd() / "lab02_outputs"

    # Keep all heavy caches on /tmp scratch disk (avoids molab's 1GB workspace persistence limit)
    os.environ.setdefault("HF_HOME", "/tmp/hf_cache")
    os.environ.setdefault("PADDLEX_HOME", "/tmp/paddlex_cache")
    os.environ.setdefault("TORCH_HOME", "/tmp/torch_cache")

    # Quick GPU check via nvidia-smi
    try:
        gpu_name = (
            subprocess.check_output(
                ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"],
                text=True,
                timeout=5,
            )
            .strip()
            .splitlines()[0]
        )
    except Exception:
        gpu_name = "NO GPU DETECTED — Attach RTX Pro 6000 in molab header!"

    mo.md(
        f"""
        # Lab 02 — One-Shot Unattended Runner (All 8 Models × 9,000 OPRB Pages)

        Upload **ONLY this single notebook** to `molab.marimo.io`, attach **NVIDIA RTX Pro 6000 (96 GB VRAM)**,
        and click **Start One-Shot Run**.

        What happens automatically:
        1. Clones latest code from your GitHub repo (`{REPO_URL}`).
        2. Creates 3 isolated `uv` virtual environments in `/tmp/oprb_envs/` (**zero pip conflicts!**).
        3. Downloads OPRB test set (9,000 pages) into `/tmp/oprb_test` + computes Dataset Statistics + 300-page stratified latency subset.
        4. Runs all **8 models** sequentially (each in its own fresh GPU subprocess with JSONL auto-resume):
           `tesseract` → `ppocr_v5` → `surya` → `glm_ocr` → `qwen2_5_vl_3b` → `deepseek_ocr_2` → `qwen3_vl_4b` → `paddleocr_vl_1_6`.
        5. Runs cross-model analysis, generates all vector PDF plots + LaTeX tables + qualitative strip, and packs **`lab02_all_results.zip`** (~150–300 MB) for 1-click download.

        **Detected GPU:** `{gpu_name}`
        """
    )
    return CLONE_DIR, LAB_DIR, OUT_ROOT, Path, REPO_URL, json, mo, os, pd, subprocess, sys


@app.cell
def _(mo):
    mode_ui = mo.ui.dropdown(
        options={
            "Quick Smoke Test (5 pages/cat = 10 pages, ~10 min)": 5,
            "Full Official Benchmark (ALL 9,000 pages, ~5–8 hours)": 0,
        },
        value="Quick Smoke Test (5 pages/cat = 10 pages, ~10 min)",
        label="Run Mode (ALWAYS do 1 Quick Smoke Test first, then switch to Full!)",
    )
    models_ui = mo.ui.multiselect(
        options=[
            "tesseract",
            "ppocr_v5",
            "surya",
            "glm_ocr",
            "qwen2_5_vl_3b",
            "deepseek_ocr_2",
            "qwen3_vl_4b",
            "paddleocr_vl_1_6",
        ],
        value=[
            "tesseract",
            "ppocr_v5",
            "surya",
            "glm_ocr",
            "qwen2_5_vl_3b",
            "deepseek_ocr_2",
            "qwen3_vl_4b",
            "paddleocr_vl_1_6",
        ],
        label="Models to execute in order",
    )
    paddle_vllm_ui = mo.ui.switch(
        value=True,
        label="Accelerate PaddleOCR-VL-1.6 with temporary local vLLM server (cuts runtime from ~2.5h to ~45m)",
    )
    latency_bench_ui = mo.ui.switch(
        value=True,
        label="Run standardized single-image (batch=1) latency & Peak VRAM bench on 300 stratified pages",
    )
    hf_repo_ui = mo.ui.text(
        value="",
        label="Private HF Dataset Repo for auto-backup every 500 pages (e.g. hoangcongly/oprb-lab02-backups; set HF_TOKEN in molab Secrets!)",
        full_width=True,
    )
    run_btn = mo.ui.run_button(label="Start One-Shot Run")
    mo.vstack([mode_ui, models_ui, paddle_vllm_ui, latency_bench_ui, hf_repo_ui, run_btn])
    return hf_repo_ui, latency_bench_ui, mode_ui, models_ui, paddle_vllm_ui, run_btn


@app.cell
def _(
    CLONE_DIR,
    LAB_DIR,
    OUT_ROOT,
    Path,
    REPO_URL,
    hf_repo_ui,
    json,
    latency_bench_ui,
    mo,
    mode_ui,
    models_ui,
    os,
    paddle_vllm_ui,
    pd,
    run_btn,
    subprocess,
    sys,
):
    mo.stop(
        not run_btn.value,
        mo.md("Configure options above (try **Quick Smoke Test** first!) and click **Start One-Shot Run**."),
    )

    # 1. Clone or pull latest Lab02 code from GitHub into /tmp
    if (CLONE_DIR / ".git").exists():
        subprocess.run(["git", "-C", str(CLONE_DIR), "pull", "--ff-only"], check=False)
    else:
        subprocess.run(["git", "clone", "--depth", "1", REPO_URL, str(CLONE_DIR)], check=True)

    is_smoke = int(mode_ui.value) > 0
    run_dir = OUT_ROOT / ("smoke_test" if is_smoke else "full_9000")
    results_dir = run_dir / "results"
    report_dir = run_dir / "report"
    bundle_zip = Path.cwd() / ("lab02_smoke_results.zip" if is_smoke else "lab02_all_results.zip")

    cmd = [
        sys.executable,
        str(LAB_DIR / "scripts" / "run_all_one_shot.py"),
        "--models",
        *list(models_ui.value),
        "--data-root",
        "/tmp/oprb_test",
        "--envs-root",
        "/tmp/oprb_envs",
        "--output-root",
        str(results_dir),
        "--report-dir",
        str(report_dir),
        "--bundle-zip",
        str(bundle_zip),
    ]
    if is_smoke:
        cmd.extend(["--max-samples-per-category", str(int(mode_ui.value)), "--latency-subset-size", "10"])
    if not latency_bench_ui.value:
        cmd.append("--skip-latency-bench")
    if paddle_vllm_ui.value:
        cmd.append("--paddle-vl-vllm-server")
    if hf_repo_ui.value.strip():
        cmd.extend(["--hf-backup-repo", hf_repo_ui.value.strip()])

    print("Running command:\n", " ".join(cmd), flush=True)
    proc = subprocess.run(cmd, env=os.environ.copy(), check=False)

    status_file = results_dir / "run_all_status.json"
    status_data = json.loads(status_file.read_text(encoding="utf-8")) if status_file.exists() else {}
    master_csv = results_dir / "analysis" / "master_overall.csv"
    master_df = pd.read_csv(master_csv) if master_csv.exists() else None

    views = [
        mo.md(
            f"## One-Shot Run Finished (exit code `{proc.returncode}`)\n"
            f"- **Total wall time:** `{status_data.get('elapsed_total_min', '?')}` minutes\n"
            f"- **Master download bundle:** `{bundle_zip}` "
            f"({'EXISTS' if bundle_zip.exists() else 'MISSING'}) — download it from molab's file sidebar!"
        ),
        mo.md("### Step-by-Step Status"),
        mo.json(status_data.get("steps", {})),
    ]
    if master_df is not None:
        views.append(mo.md("### Master Comparison Table (All Completed Models)"))
        views.append(mo.ui.table(master_df))
    mo.vstack(views)
    return


if __name__ == "__main__":
    app.run()
