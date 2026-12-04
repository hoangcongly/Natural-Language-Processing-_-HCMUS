# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "marimo>=0.13.0",
#   "huggingface_hub>=0.30.0",
#   "jiwer>=3.0.0",
#   "pandas>=2.0.0",
#   "numpy>=1.26.0",
#   "matplotlib>=3.8.0",
#   "Pillow>=10.0.0",
#   "tqdm>=4.66.0",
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
    import pandas as pd

    # Auto-detect oprb_bench either in ./src or unzipped from oprb_lab02_code.zip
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
        # Lab 02 — Step 0: OPRB Test-Set Preparation & Dataset Statistics
        Downloads **ONLY** `test/{text,nontext}/{img,gt}.tar.gz` into `/tmp/oprb_test` (scratch disk on molab),
        builds the deterministic 300-image stratified latency subset, computes full Dataset Statistics,
        and renders the 6-occlusion visual grid.
        """
    )
    return Path, cwd, json, mo, pd


@app.cell
def _(mo):
    data_root_ui = mo.ui.text(value="/tmp/oprb_test", label="Scratch data dir (keep under /tmp on molab)")
    latency_n_ui = mo.ui.number(value=300, start=24, stop=1000, step=12, label="Stratified latency subset size")
    run_btn = mo.ui.run_button(label="Download OPRB Test (9,000 pages) & Compute Stats")
    mo.vstack([data_root_ui, latency_n_ui, run_btn])
    return data_root_ui, latency_n_ui, run_btn


@app.cell
def _(Path, cwd, data_root_ui, json, latency_n_ui, mo, pd, run_btn):
    mo.stop(not run_btn.value, mo.md("Click the button above to download OPRB test and compute statistics."))

    from oprb_bench.dataset import (
        build_stratified_latency_subset,
        collect_test_pairs,
        compute_dataset_statistics,
        download_oprb_test,
        render_occlusion_showcase,
    )

    data_root = Path(data_root_ui.value)
    out_dir = cwd / "results" / "dataset_stats"
    fig_dir = cwd / "report" / "figures"
    out_dir.mkdir(parents=True, exist_ok=True)
    fig_dir.mkdir(parents=True, exist_ok=True)

    download_oprb_test(data_root)
    pairs = collect_test_pairs(data_root)

    latency_ids = build_stratified_latency_subset(
        pairs, total_samples=int(latency_n_ui.value), seed=42
    )
    (out_dir / "latency_subset.json").write_text(json.dumps(latency_ids, indent=2), encoding="utf-8")

    stats = compute_dataset_statistics(pairs, out_dir, inspect_image_dims=True)
    grid_path = render_occlusion_showcase(pairs, fig_dir / "fig_occlusion_grid.pdf", prefer_category="text", seed=42)

    type_table = pd.read_csv(out_dir / "dataset_by_occlusion_type.csv")
    dens_table = pd.read_csv(out_dir / "dataset_by_density.csv")

    mo.vstack(
        [
            mo.md(f"**Done!** Paired **{len(pairs):,}** pages. Saved stats to `{out_dir}` and grid to `{grid_path}`."),
            mo.md("### Occlusion Type × Region"),
            mo.ui.table(type_table),
            mo.md("### Occlusion Density × Region"),
            mo.ui.table(dens_table),
            mo.image(src=str(grid_path.with_suffix(".png")), width=720) if grid_path else mo.md(""),
        ]
    )
    return


if __name__ == "__main__":
    app.run()
