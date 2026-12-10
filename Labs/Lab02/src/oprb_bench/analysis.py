"""Cross-model evaluation aggregator, LaTeX table generator, publication plots, and qualitative miner."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .config import DENSITY_LABEL_MAP, MODEL_ORDER, MODEL_REGISTRY, OCCLUSION_GROUP_MAP
from .io_utils import deduplicate_records, load_jsonl
from .metrics import compute_dual_metrics

FAMILY_COLORS = {
    "OCR Model": "#0072B2",          # Blue (Okabe-Ito)
    "Specialized OCR-VLM": "#D55E00", # Vermilion
    "General VLM": "#009E73",        # Bluish green
}

FAMILY_MARKERS = {
    "OCR Model": "s",
    "Specialized OCR-VLM": "o",
    "General VLM": "^",
}

OCCLUSION_TYPE_ORDER = [
    "Through_Stamp",
    "Through_Dust",
    "Black_Ink",
    "Sim",
    "White_Whitener",
    "White_Burnt",
]

DENSITY_LABEL_ORDER = ["0.5%", "1.0%", "2.0%", "3.0%"]


def _apply_pub_style() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 8.5,
            "axes.titlesize": 9.5,
            "axes.labelsize": 8.5,
            "xtick.labelsize": 7.8,
            "ytick.labelsize": 7.8,
            "legend.fontsize": 7.4,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.alpha": 0.25,
            "grid.linestyle": "--",
            "figure.dpi": 200,
        }
    )


def _weights_gib(spec) -> float:
    """Approximate weight memory from parameter count and precision (FP32 = 4 B, BF16/FP16 = 2 B)."""
    prec = str(spec.default_precision).upper()
    if "INT8" in prec:
        bytes_per_param = 1.0
    else:
        bytes_per_param = 4.0 if ("FP32" in prec and "16" not in prec) else 2.0
    return round(spec.params_m * 1e6 * bytes_per_param / (2**30), 2)


def load_model_results(
    results_root: Path,
    rescore: bool = False,
    normalize_case: bool = True,
) -> Tuple[Dict[str, pd.DataFrame], Dict[str, dict]]:
    """Load per-image predictions and run_configs for every evaluated model under results_root."""
    results_root = Path(results_root)
    dfs: Dict[str, pd.DataFrame] = {}
    configs: Dict[str, dict] = {}

    for key in MODEL_ORDER:
        model_dir = results_root / key
        if not model_dir.exists():
            continue
        jsonl_path = model_dir / "per_image_results.jsonl"
        if not jsonl_path.exists():
            jsonl_path = model_dir / "per_image_results.jsonl.gz"
        csv_path = model_dir / "per_image_results.csv"

        if jsonl_path.exists():
            rows = deduplicate_records(load_jsonl(jsonl_path))
            df = pd.DataFrame(rows)
        elif csv_path.exists():
            df = pd.read_csv(csv_path)
        else:
            continue

        if df.empty:
            continue

        if "occlusion_group" not in df.columns and "occlusion_type" in df.columns:
            df["occlusion_group"] = df["occlusion_type"].map(
                lambda x: OCCLUSION_GROUP_MAP.get(str(x), "Other")
            )
        if "occlusion_density_label" not in df.columns and "occlusion_density" in df.columns:
            df["occlusion_density_label"] = df["occlusion_density"].map(
                lambda x: DENSITY_LABEL_MAP.get(str(x), str(x))
            )

        if rescore or "plain_token_f1" not in df.columns:
            rescored_rows = []
            for rec in df.to_dict(orient="records"):
                if rec.get("status") == "ok" and rec.get("ground_truth"):
                    pred = "" if pd.isna(rec.get("prediction")) else str(rec.get("prediction"))
                    gt = str(rec.get("ground_truth"))
                    rec.update(compute_dual_metrics(gt, pred, normalize_case=normalize_case))
                rescored_rows.append(rec)
            df = pd.DataFrame(rescored_rows)

        dfs[key] = df

        cfg_path = model_dir / "run_config.json"
        cfg = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path.exists() else {}
        lat_path = model_dir / "latency_benchmark.json"
        if lat_path.exists():
            cfg["latency_benchmark"] = json.loads(lat_path.read_text(encoding="utf-8"))
        configs[key] = cfg

    return dfs, configs


def build_master_tables(
    dfs: Dict[str, pd.DataFrame],
    configs: Dict[str, dict],
) -> Dict[str, pd.DataFrame]:
    """Compute overall, text-vs-nontext, occlusion-type, occlusion-group, and density tables."""
    overall_rows: List[dict] = []
    by_type_rows: List[dict] = []
    by_group_rows: List[dict] = []
    by_density_rows: List[dict] = []

    for key, df in dfs.items():
        spec = MODEL_REGISTRY[key]
        cfg = configs.get(key, {})
        lat_bench = cfg.get("latency_benchmark") or {}

        ok = df.loc[df["status"] == "ok"].copy()
        n_total = len(df)
        n_ok = len(ok)
        if n_ok == 0:
            continue

        txt = ok.loc[ok["category"] == "text"]
        nontxt = ok.loc[ok["category"] == "nontext"]

        def _mean(sub: pd.DataFrame, col: str) -> float:
            return float(sub[col].mean()) if (len(sub) and col in sub.columns) else float("nan")

        def _median(sub: pd.DataFrame, col: str) -> float:
            return float(sub[col].median()) if (len(sub) and col in sub.columns) else float("nan")

        bench_lat = lat_bench.get("single_img_latency_mean_sec")
        eval_lat = _mean(ok, "latency_sec")
        std_latency = float(bench_lat) if bench_lat is not None else eval_lat

        peak_vram = lat_bench.get("peak_vram_gib") or cfg.get("peak_vram_gib")
        trunc_pct = (
            100.0 * float(ok["possibly_truncated"].fillna(False).astype(bool).sum()) / n_ok
            if "possibly_truncated" in ok.columns
            else 0.0
        )

        row = {
            "model_key": key,
            "model_name": spec.display_name,
            "short_name": spec.short_name,
            "family": spec.family,
            "paradigm": spec.paradigm,
            "params_m": spec.params_m,
            "params_label": spec.params_label,
            "n_total": n_total,
            "n_ok": n_ok,
            "error_pct": 100.0 * (n_total - n_ok) / max(1, n_total),
            "trunc_pct": trunc_pct,
            # Primary Raw metrics (strict instructor notebook protocol)
            "cer": _mean(ok, "cer"),
            "wer": _mean(ok, "wer"),
            "precision": _mean(ok, "token_precision"),
            "recall": _mean(ok, "token_recall"),
            "f1": _mean(ok, "token_f1"),
            "median_cer": _median(ok, "cer"),
            "median_wer": _median(ok, "wer"),
            # Text vs Non-Text (Raw)
            "text_cer": _mean(txt, "cer"),
            "nontext_cer": _mean(nontxt, "cer"),
            "delta_cer": _mean(txt, "cer") - _mean(nontxt, "cer"),
            "text_wer": _mean(txt, "wer"),
            "nontext_wer": _mean(nontxt, "wer"),
            "text_f1": _mean(txt, "token_f1"),
            "nontext_f1": _mean(nontxt, "token_f1"),
            "delta_f1": _mean(txt, "token_f1") - _mean(nontxt, "token_f1"),
            # Secondary Plain-Text Normalized metrics (markup-stripped)
            "plain_cer": _mean(ok, "plain_cer"),
            "plain_wer": _mean(ok, "plain_wer"),
            "plain_precision": _mean(ok, "plain_token_precision"),
            "plain_recall": _mean(ok, "plain_token_recall"),
            "plain_f1": _mean(ok, "plain_token_f1"),
            "plain_text_cer": _mean(txt, "plain_cer"),
            "plain_nontext_cer": _mean(nontxt, "plain_cer"),
            "plain_text_f1": _mean(txt, "plain_token_f1"),
            "plain_nontext_f1": _mean(nontxt, "plain_token_f1"),
            "plain_delta_f1": _mean(txt, "plain_token_f1") - _mean(nontxt, "plain_token_f1"),
            # Efficiency
            "latency_sec": std_latency,
            "eval_latency_sec": eval_lat,
            "throughput_pps": cfg.get("throughput_pages_per_sec"),
            "peak_vram_gib": float(peak_vram) if peak_vram is not None else float("nan"),
            "weights_gib_est": _weights_gib(spec),
            "vram_measurement": str(lat_bench.get("vram_measurement") or cfg.get("vram_measurement") or ""),
        }
        overall_rows.append(row)

        # Grouped breakdowns
        for (cat, otype), grp in ok.groupby(["category", "occlusion_type"], dropna=False):
            by_type_rows.append(
                {
                    "model_key": key,
                    "short_name": spec.short_name,
                    "family": spec.family,
                    "category": cat,
                    "occlusion_type": otype,
                    "occlusion_group": OCCLUSION_GROUP_MAP.get(str(otype), "Other"),
                    "n": len(grp),
                    "cer": _mean(grp, "cer"),
                    "wer": _mean(grp, "wer"),
                    "precision": _mean(grp, "token_precision"),
                    "recall": _mean(grp, "token_recall"),
                    "f1": _mean(grp, "token_f1"),
                    "plain_cer": _mean(grp, "plain_cer"),
                    "plain_wer": _mean(grp, "plain_wer"),
                    "plain_precision": _mean(grp, "plain_token_precision"),
                    "plain_recall": _mean(grp, "plain_token_recall"),
                    "plain_f1": _mean(grp, "plain_token_f1"),
                }
            )

        for (cat, ogrp), grp in ok.groupby(["category", "occlusion_group"], dropna=False):
            by_group_rows.append(
                {
                    "model_key": key,
                    "short_name": spec.short_name,
                    "family": spec.family,
                    "category": cat,
                    "occlusion_group": ogrp,
                    "n": len(grp),
                    "cer": _mean(grp, "cer"),
                    "wer": _mean(grp, "wer"),
                    "precision": _mean(grp, "token_precision"),
                    "recall": _mean(grp, "token_recall"),
                    "f1": _mean(grp, "token_f1"),
                    "plain_cer": _mean(grp, "plain_cer"),
                    "plain_f1": _mean(grp, "plain_token_f1"),
                }
            )

        for (cat, dens), grp in ok.groupby(["category", "occlusion_density_label"], dropna=False):
            by_density_rows.append(
                {
                    "model_key": key,
                    "short_name": spec.short_name,
                    "family": spec.family,
                    "category": cat,
                    "density": dens,
                    "n": len(grp),
                    "cer": _mean(grp, "cer"),
                    "wer": _mean(grp, "wer"),
                    "f1": _mean(grp, "token_f1"),
                    "plain_cer": _mean(grp, "plain_cer"),
                    "plain_f1": _mean(grp, "plain_token_f1"),
                }
            )

    return {
        "overall": pd.DataFrame(overall_rows),
        "by_type": pd.DataFrame(by_type_rows),
        "by_group": pd.DataFrame(by_group_rows),
        "by_density": pd.DataFrame(by_density_rows),
    }


def plot_robustness_combined(
    by_type: pd.DataFrame,
    by_density: pd.DataFrame,
    output_path: Path,
    metric: str = "plain_f1",
) -> None:
    """Generate 2-panel robustness figure: (a) Occlusion Type heatmap, (b) Density degradation curves."""
    _apply_pub_style()
    text_types = by_type.loc[by_type["category"] == "text"].copy()
    text_dens = by_density.loc[by_density["category"] == "text"].copy()
    if text_types.empty:
        text_types = by_type.copy()
    if text_dens.empty:
        text_dens = by_density.copy()

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(10.4, 3.65), gridspec_kw={"width_ratios": [1.18, 1.0]}
    )

    # Panel (a): Heatmap of metric by model x 6 occlusion types
    model_names = [MODEL_REGISTRY[k].short_name for k in MODEL_ORDER if k in set(text_types["model_key"])]
    occ_cols = [t for t in OCCLUSION_TYPE_ORDER if t in set(text_types["occlusion_type"])]
    for t in sorted(set(text_types["occlusion_type"])):
        if t not in occ_cols:
            occ_cols.append(t)

    piv = (
        text_types.pivot_table(index="short_name", columns="occlusion_type", values=metric, aggfunc="mean")
        .reindex(index=model_names, columns=occ_cols)
    )
    is_error_metric = "cer" in metric or "wer" in metric
    cmap = "YlOrRd" if is_error_metric else "YlGnBu"
    im = ax1.imshow(piv.values, aspect="auto", cmap=cmap)
    ax1.set_yticks(range(len(piv.index)))
    ax1.set_yticklabels(piv.index)
    ax1.set_xticks(range(len(piv.columns)))
    ax1.set_xticklabels([c.replace("_", "\n") for c in piv.columns], fontsize=7.4)
    metric_label = "Plain-Text Token F1 (higher is better)" if metric == "plain_f1" else metric.upper()
    ax1.set_title(f"(a) Text-Region Robustness by Occlusion Type ({metric_label})", fontsize=8.8, fontweight="bold")
    ax1.grid(False)

    vmin, vmax = np.nanmin(piv.values), np.nanmax(piv.values)
    mid = (vmin + vmax) / 2.0 if np.isfinite(vmin) and np.isfinite(vmax) else 0.5
    for i in range(piv.shape[0]):
        for j in range(piv.shape[1]):
            val = piv.values[i, j]
            if np.isfinite(val):
                txt_color = "white" if val > mid else "#111111"
                ax1.text(j, i, f"{val:.3f}", ha="center", va="center", color=txt_color, fontsize=7.1, fontweight="bold")

    # Group separator lines between See-Through (0-1), Dark Opaque (2-3), Light Opaque (4-5)
    for sep in (1.5, 3.5):
        if sep < len(occ_cols) - 0.5:
            ax1.axvline(sep, color="white", linewidth=2.0)

    cbar = fig.colorbar(im, ax=ax1, fraction=0.042, pad=0.02)
    cbar.ax.tick_params(labelsize=7.2)

    # Panel (b): Density degradation curves (0.5% -> 3.0%)
    # Only real area densities: Sim / Through_Stamp pages ("n/a") have no density label
    dens_present = [d for d in DENSITY_LABEL_ORDER if d in set(text_dens["density"])]

    x_pos = np.arange(len(dens_present))
    linestyles = ["-", "--", "-.", ":"]
    family_idx_counter: Dict[str, int] = {}

    for key in MODEL_ORDER:
        sub = text_dens.loc[text_dens["model_key"] == key]
        if sub.empty:
            continue
        spec = MODEL_REGISTRY[key]
        f_idx = family_idx_counter.get(spec.family, 0)
        family_idx_counter[spec.family] = f_idx + 1

        ys = [
            float(sub.loc[sub["density"] == d, metric].mean())
            if d in set(sub["density"])
            else float("nan")
            for d in dens_present
        ]
        ax2.plot(
            x_pos,
            ys,
            label=spec.short_name,
            color=FAMILY_COLORS[spec.family],
            marker=FAMILY_MARKERS[spec.family],
            linestyle=linestyles[f_idx % len(linestyles)],
            linewidth=1.6,
            markersize=5.0,
        )

    ax2.set_xticks(x_pos)
    ax2.set_xticklabels(dens_present)
    ax2.set_xlabel("Occlusion Area Density (Text Region)")
    ax2.set_ylabel("Plain-Text Token F1" if metric == "plain_f1" else metric.upper())
    ax2.set_title("(b) Performance Degradation vs. Occlusion Density", fontsize=8.8, fontweight="bold")
    ax2.legend(loc="best", frameon=True, framealpha=0.88, ncol=2)

    plt.tight_layout(pad=0.9)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, bbox_inches="tight")
    fig.savefig(output_path.with_suffix(".png"), dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_pareto_efficiency(
    overall: pd.DataFrame,
    output_path: Path,
    metric: str = "plain_f1",
) -> None:
    """Generate Pareto scatter plot: Accuracy vs Latency (log-scale) with bubble size = Params."""
    _apply_pub_style()
    df = overall.dropna(subset=["latency_sec", metric]).copy()
    if df.empty:
        return

    fig, ax = plt.subplots(figsize=(5.4, 3.3))

    for family in ("OCR Model", "Specialized OCR-VLM", "General VLM"):
        sub = df.loc[df["family"] == family]
        if sub.empty:
            continue
        sizes = 45.0 + 38.0 * np.sqrt(sub["params_m"].astype(float).clip(lower=10.0) / 15.0)
        ax.scatter(
            sub["latency_sec"],
            sub[metric],
            s=sizes,
            c=FAMILY_COLORS[family],
            marker=FAMILY_MARKERS[family],
            alpha=0.86,
            edgecolors="#222222",
            linewidths=0.7,
            label=family,
            zorder=4,
        )

    # Compute Pareto frontier (minimize latency_sec, maximize metric)
    ordered = df.sort_values("latency_sec", ascending=True)
    frontier_x, frontier_y = [], []
    best_y = -1e9
    for _, r in ordered.iterrows():
        y_val = float(r[metric])
        if y_val > best_y:
            frontier_x.append(float(r["latency_sec"]))
            frontier_y.append(y_val)
            best_y = y_val
    if len(frontier_x) >= 2:
        ax.plot(
            frontier_x,
            frontier_y,
            linestyle="--",
            color="#555555",
            linewidth=1.1,
            label="Pareto Frontier",
            zorder=3,
        )

    # Smart non-overlapping label offsets
    for idx, (_, r) in enumerate(df.iterrows()):
        dy = 6 if idx % 2 == 0 else -11
        ax.annotate(
            f"{r['short_name']}\n({r['params_label']})",
            xy=(float(r["latency_sec"]), float(r[metric])),
            xytext=(5, dy),
            textcoords="offset points",
            fontsize=6.9,
            color="#111111",
        )

    ax.set_xscale("log")
    ax.set_xlabel("Single-Image Inference Latency (s/image, log scale, lower is faster)")
    ax.set_ylabel("Plain-Text Token F1 (higher is better)" if metric == "plain_f1" else metric.upper())
    ax.set_title("Accuracy–Efficiency Trade-off (Bubble Size ∝ Parameter Count)", fontsize=8.8, fontweight="bold")
    ax.legend(loc="lower right", frameon=True, framealpha=0.9)

    plt.tight_layout(pad=0.6)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, bbox_inches="tight")
    fig.savefig(output_path.with_suffix(".png"), dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_reading_order_and_markup_diagnostic(
    overall: pd.DataFrame,
    output_path: Path,
) -> None:
    """Diagnostic chart showing (a) Raw vs Plain-Text CER (markup penalty) & (b) BoW F1 vs 1-WER."""
    _apply_pub_style()
    if overall.empty:
        return

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 3.3))
    x = np.arange(len(overall))
    w = 0.36

    ax1.bar(x - w / 2, overall["cer"], width=w, label="Raw CER (Strict Notebook)", color="#56B4E9")
    ax1.bar(x + w / 2, overall["plain_cer"], width=w, label="Plain-Text CER (Markup Stripped)", color="#D55E00")
    ax1.set_xticks(x)
    ax1.set_xticklabels(overall["short_name"], rotation=25, ha="right")
    ax1.set_ylabel("Mean CER (lower is better)")
    ax1.set_title("(a) Markup Penalty: Raw vs. Plain-Text CER", fontsize=8.8, fontweight="bold")
    ax1.legend(fontsize=7.2)

    ax2.bar(x - w / 2, overall["plain_f1"], width=w, label="Order-Free Token F1", color="#009E73")
    ax2.bar(
        x + w / 2,
        (1.0 - overall["plain_wer"]).clip(lower=0.0),
        width=w,
        label="Order-Sensitive (1 - WER)",
        color="#CC79A7",
    )
    ax2.set_xticks(x)
    ax2.set_xticklabels(overall["short_name"], rotation=25, ha="right")
    ax2.set_ylabel("Score (higher is better)")
    ax2.set_title("(b) Reading-Order Gap: Token F1 vs. (1 - WER)", fontsize=8.8, fontweight="bold")
    ax2.legend(fontsize=7.2)

    plt.tight_layout(pad=0.8)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, bbox_inches="tight")
    fig.savefig(output_path.with_suffix(".png"), dpi=200, bbox_inches="tight")
    plt.close(fig)


def _fmt_ranked(val: float, best: float, second: float, fmt: str = "{:.3f}") -> str:
    if not np.isfinite(val):
        return "--"
    s = fmt.format(val)
    if np.isfinite(best) and abs(val - best) < 1e-9:
        return f"\\textbf{{{s}}}"
    if np.isfinite(second) and abs(val - second) < 1e-9:
        return f"\\underline{{{s}}}"
    return s


def _best_and_second(series: pd.Series, lower_is_better: bool) -> Tuple[float, float]:
    vals = sorted({float(v) for v in series.dropna() if np.isfinite(v)}, reverse=not lower_is_better)
    best = vals[0] if len(vals) >= 1 else float("nan")
    second = vals[1] if len(vals) >= 2 else float("nan")
    return best, second


def generate_latex_tables(
    overall: pd.DataFrame,
    dataset_stats: Optional[dict],
    generated_dir: Path,
    dataset_stats_dir: Optional[Path] = None,
) -> None:
    """Write ready-to-\\input LaTeX tables for the 3-page A4 report."""
    generated_dir = Path(generated_dir)
    generated_dir.mkdir(parents=True, exist_ok=True)

    # 1. Main Quantitative Results Table (Table 2 in paper)
    if not overall.empty:
        b_cer, s_cer = _best_and_second(overall["cer"], lower_is_better=True)
        b_wer, s_wer = _best_and_second(overall["wer"], lower_is_better=True)
        b_p, s_p = _best_and_second(overall["precision"], lower_is_better=False)
        b_r, s_r = _best_and_second(overall["recall"], lower_is_better=False)
        b_f1, s_f1 = _best_and_second(overall["f1"], lower_is_better=False)
        b_pf1, s_pf1 = _best_and_second(overall["plain_f1"], lower_is_better=False)
        b_tf1, s_tf1 = _best_and_second(overall["plain_text_f1"], lower_is_better=False)
        b_nf1, s_nf1 = _best_and_second(overall["plain_nontext_f1"], lower_is_better=False)
        b_lat, s_lat = _best_and_second(overall["latency_sec"], lower_is_better=True)

        lines = [
            r"\begin{table*}[t]",
            r"\centering",
            r"\caption{Kết quả đánh giá zero-shot trên toàn bộ 9,000 trang kiểm thử OPRB (6,000 \texttt{text}, 3,000 \texttt{nontext}; 0 trang lỗi). Các cột CER--F1 chấm thô đúng theo notebook mẫu; \emph{Plain F1} dùng chung cho mọi mô hình một bộ lọc bỏ thẻ Markdown/HTML, \texttt{(cid:N)} và ký hiệu \texttt{\#\#LT\#\#} của GT (8,999 trang còn chữ); \emph{Text F1}, \emph{NonTxt F1} và $\Delta_{\text{occ}}=\text{F1}_{\text{text}}-\text{F1}_{\text{nontext}}$ tính theo Plain F1. \emph{Trễ} = thời gian xử lý trung bình 1 ảnh (\texttt{batch=1}, 300 trang, $^{\dagger}$CPU). \textbf{In đậm}: tốt nhất, \underline{gạch chân}: tốt thứ hai.}",
            r"\label{tab:main_results}",
            r"\scriptsize",
            r"\setlength{\tabcolsep}{3.2pt}",
            r"\renewcommand{\arraystretch}{1.08}",
            r"\begin{tabular}{@{}l l r ccccc c ccc r@{}}",
            r"\toprule",
            r"Mô hình & Nhóm & Tham số & CER$\downarrow$ & WER$\downarrow$ & Prec$\uparrow$ & Rec$\uparrow$ & F1$\uparrow$ & Plain F1$\uparrow$ & Text F1 & NonTxt F1 & $\Delta_{\text{occ}}$ & Trễ (s)$\downarrow$ \\",
            r"\midrule",
        ]
        prev_family = None
        for _, r in overall.iterrows():
            if prev_family is not None and r["family"] != prev_family:
                lines.append(r"\midrule")
            prev_family = r["family"]
            fam_short = (
                "OCR"
                if r["family"] == "OCR Model"
                else ("OCR-VLM" if r["family"] == "Specialized OCR-VLM" else "Gen-VLM")
            )
            delta_str = f"${r['plain_delta_f1']:+.3f}$" if np.isfinite(r["plain_delta_f1"]) else "--"
            params_tex = (
                str(r["params_label"]).replace(" (CPU)", "$^{\\dagger}$").replace("~", "$\\sim$")
            )
            row_tex = (
                f"{r['short_name']} & {fam_short} & {params_tex} & "
                f"{_fmt_ranked(r['cer'], b_cer, s_cer)} & "
                f"{_fmt_ranked(r['wer'], b_wer, s_wer)} & "
                f"{_fmt_ranked(r['precision'], b_p, s_p)} & "
                f"{_fmt_ranked(r['recall'], b_r, s_r)} & "
                f"{_fmt_ranked(r['f1'], b_f1, s_f1)} & "
                f"{_fmt_ranked(r['plain_f1'], b_pf1, s_pf1)} & "
                f"{_fmt_ranked(r['plain_text_f1'], b_tf1, s_tf1)} & "
                f"{_fmt_ranked(r['plain_nontext_f1'], b_nf1, s_nf1)} & "
                f"{delta_str} & "
                f"{_fmt_ranked(r['latency_sec'], b_lat, s_lat, '{:.2f}')} \\\\"
            )
            lines.append(row_tex)

        lines.extend(
            [
                r"\bottomrule",
                r"\end{tabular}",
                r"\end{table*}",
            ]
        )
        (generated_dir / "table_main.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # 2. Dataset Statistics Table (Table 1 in paper)
    if dataset_stats:
        cat_counts = dataset_stats.get("category_counts", {})
        tok = dataset_stats.get("tokens_per_page", {})
        img = dataset_stats.get("image_dimensions", {})
        eq_pct = dataset_stats.get("pages_with_equation_pct", 0.0)
        tb_pct = dataset_stats.get("pages_with_table_pct", 0.0)
        n_types = len(dataset_stats.get("occlusion_type_counts", {})) or 6
        dens_counts = dataset_stats.get("occlusion_density_counts", {})
        dens_levels = [d for d in DENSITY_LABEL_ORDER if d in dens_counts]
        dens_hdr = " / ".join(d.replace("%", "") for d in dens_levels)
        dens_vals = " / ".join(f"{int(dens_counts[d]):,}" for d in dens_levels)
        n_no_dens = int(sum(v for k, v in dens_counts.items() if k not in dens_levels))
        # Real-word statistics (without the ##LTLine##/##LTFigure## placeholders) when available
        content_csv = Path(dataset_stats_dir or ".") / "dataset_content_by_category.csv"
        words_row = (
            f"Số từ GT/trang: TB $\\pm$ ĐLC (trung vị) & {tok.get('mean', 0):,.0f} $\\pm$ "
            f"{tok.get('std', 0):,.0f} ({tok.get('median', 0):.0f}) \\\\"
        )
        lt_row = None
        if content_csv.exists():
            cc = pd.read_csv(content_csv).set_index("category")
            if "all" in cc.index and "mean_text_words" in cc.columns:
                a_ = cc.loc["all"]
                words_row = (
                    f"Số từ thật/trang: TB $\\pm$ ĐLC (trung vị) & {a_['mean_text_words']:,.0f} $\\pm$ "
                    f"{a_['std_text_words']:,.0f} ({a_['median_text_words']:.0f}) \\\\"
                )
                lt_row = (
                    "Ký hiệu \\texttt{\\#\\#LT\\#\\#} trong GT (\\texttt{text} / \\texttt{nontext}) & "
                    f"{cc.loc['text', 'pct_tokens_lt_placeholder']:.1f}\\% / "
                    f"{cc.loc['nontext', 'pct_tokens_lt_placeholder']:.1f}\\% số token \\\\"
                )
        ds_lines = [
            r"\begin{table}[!h]",
            r"\centering",
            r"\caption{Thống kê tập kiểm thử OPRB (9,000 trang).}",
            r"\label{tab:dataset_stats}",
            r"\scriptsize",
            r"\setlength{\tabcolsep}{3.6pt}",
            r"\begin{tabular}{@{}lr@{}}",
            r"\toprule",
            r"Thuộc tính & Giá trị \\",
            r"\midrule",
            f"Tổng số trang (\\texttt{{text}} / \\texttt{{nontext}}) & {dataset_stats.get('total_pages', 9000):,} ({cat_counts.get('text', 6000):,} / {cat_counts.get('nontext', 3000):,}) \\\\",
            f"Loại che khuất (3 nhóm) & {n_types} (Xuyên thấu, Tối đục, Sáng đục) \\\\",
            f"Mật độ ({dens_hdr}\\% / không nhãn) & {dens_vals} / {n_no_dens:,} \\\\",
            words_row,
            *([lt_row] if lt_row else []),
            f"Trang có công thức / bảng & {eq_pct:.1f}\\% / {tb_pct:.1f}\\% \\\\",
            f"Kích thước ảnh trung vị (rộng $\\times$ cao) & {img.get('width_median', 0)} $\\times$ {img.get('height_median', 0)} px \\\\",
            r"\bottomrule",
            r"\end{tabular}",
            r"\end{table}",
        ]
        (generated_dir / "table_dataset.tex").write_text("\n".join(ds_lines) + "\n", encoding="utf-8")


def mine_qualitative_candidates(
    dfs: Dict[str, pd.DataFrame],
    output_dir: Path,
    top_k: int = 5,
) -> dict:
    """Automatically surface high-contrast qualitative examples across all evaluated models."""
    output_dir = Path(output_dir)
    if not dfs:
        return {}

    # Align per-sample plain_f1, plain_cer, plain_wer, precision, recall across models
    common_ids = None
    for df in dfs.values():
        ok_ids = set(df.loc[df["status"] == "ok", "sample_id"])
        common_ids = ok_ids if common_ids is None else (common_ids & ok_ids)
    if not common_ids:
        return {}

    first_df = next(iter(dfs.values()))
    meta = (
        first_df.loc[first_df["sample_id"].isin(common_ids)]
        .drop_duplicates("sample_id")
        .set_index("sample_id")
    )

    f1_mat = pd.DataFrame(index=sorted(common_ids))
    wer_mat = pd.DataFrame(index=sorted(common_ids))
    prec_mat = pd.DataFrame(index=sorted(common_ids))
    trunc_mat = pd.DataFrame(index=sorted(common_ids))

    for key, df in dfs.items():
        sub = df.loc[df["sample_id"].isin(common_ids)].drop_duplicates("sample_id").set_index("sample_id")
        f1_mat[key] = sub["plain_token_f1"] if "plain_token_f1" in sub else sub["token_f1"]
        wer_mat[key] = sub["plain_wer"] if "plain_wer" in sub else sub["wer"]
        prec_mat[key] = sub["plain_token_precision"] if "plain_token_precision" in sub else sub["token_precision"]
        trunc_mat[key] = sub["possibly_truncated"].fillna(False).astype(bool) if "possibly_truncated" in sub else False

    ocr_keys = [k for k in dfs if MODEL_REGISTRY[k].family == "OCR Model"]
    vlm_keys = [k for k in dfs if MODEL_REGISTRY[k].family != "OCR Model"]

    def _pack(sample_ids: List[str]) -> List[dict]:
        packed = []
        for sid in sample_ids:
            m = meta.loc[sid]
            per_model = {}
            for key, df in dfs.items():
                r = df.loc[df["sample_id"] == sid].iloc[0]
                per_model[key] = {
                    "cer": float(r.get("cer", float("nan"))),
                    "wer": float(r.get("wer", float("nan"))),
                    "f1": float(r.get("token_f1", float("nan"))),
                    "plain_f1": float(r.get("plain_token_f1", r.get("token_f1", float("nan")))),
                    "possibly_truncated": bool(r.get("possibly_truncated", False)),
                    "prediction_preview": str(r.get("prediction", ""))[:500],
                }
            packed.append(
                {
                    "sample_id": sid,
                    "category": str(m.get("category", "")),
                    "occlusion_type": str(m.get("occlusion_type", "")),
                    "occlusion_group": str(m.get("occlusion_group", "")),
                    "occlusion_density": str(m.get("occlusion_density_label", "")),
                    "image_path": str(m.get("image_path", "")),
                    "gt_preview": str(m.get("ground_truth", ""))[:500],
                    "models": per_model,
                }
            )
        return packed

    candidates: Dict[str, List[dict]] = {}
    text_ids = [sid for sid in f1_mat.index if meta.loc[sid, "category"] == "text"] or list(f1_mat.index)

    # 1. See-through win: VLMs strongly outperform traditional OCR on Through_Stamp / Through_Dust
    st_ids = [sid for sid in text_ids if meta.loc[sid, "occlusion_group"] == "See-Through"]
    if st_ids and ocr_keys and vlm_keys:
        gap = f1_mat.loc[st_ids, vlm_keys].max(axis=1) - f1_mat.loc[st_ids, ocr_keys].min(axis=1)
        candidates["see_through_vlm_win"] = _pack(gap.sort_values(ascending=False).head(top_k).index.tolist())

    # 2. Dark opaque contrast: Black_Scribble / Black_Ink false-positive Precision drop in OCR
    dk_ids = [sid for sid in text_ids if meta.loc[sid, "occlusion_group"] == "Dark Opaque"]
    if dk_ids and ocr_keys and vlm_keys:
        gap = prec_mat.loc[dk_ids, vlm_keys].max(axis=1) - prec_mat.loc[dk_ids, ocr_keys].min(axis=1)
        candidates["dark_opaque_precision_contrast"] = _pack(gap.sort_values(ascending=False).head(top_k).index.tolist())

    # 3. Light opaque hard failure: White_Whitener / White_Burnt lowest mean F1 across all models
    lt_ids = [sid for sid in text_ids if meta.loc[sid, "occlusion_group"] == "Light Opaque"]
    if lt_ids:
        hardest = f1_mat.loc[lt_ids].mean(axis=1).sort_values(ascending=True)
        candidates["light_opaque_hard_failure"] = _pack(hardest.head(top_k).index.tolist())

    # 4. Reading-order gap (high BoW F1 yet high WER) & Truncation failures
    ro_score = f1_mat.loc[text_ids].mean(axis=1) * wer_mat.loc[text_ids].mean(axis=1)
    candidates["reading_order_mismatch"] = _pack(ro_score.sort_values(ascending=False).head(top_k).index.tolist())

    trunc_any = trunc_mat.any(axis=1)
    trunc_ids = trunc_mat.index[trunc_any].tolist()
    if trunc_ids:
        candidates["vlm_truncation_cases"] = _pack(trunc_ids[:top_k])

    (output_dir / "qualitative_candidates.json").write_text(
        json.dumps(candidates, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return candidates


def _md_table(df: pd.DataFrame, cols: List[str], floatfmt: str = "{:.3f}") -> str:
    cols = [c for c in cols if c in df.columns]
    if df.empty or not cols:
        return "_(no data)_\n"
    lines = ["| " + " | ".join(str(c) for c in cols) + " |", "|" + "|".join(["---"] * len(cols)) + "|"]
    for _, r in df.iterrows():
        cells = []
        for c in cols:
            v = r[c]
            if isinstance(v, (float, np.floating)):
                cells.append(floatfmt.format(v) if np.isfinite(v) else "--")
            else:
                cells.append(str(v))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def write_report_facts(tables: Dict[str, pd.DataFrame], analysis_dir: Path) -> Path:
    """Write a Markdown digest of every number needed to fill the report's [TODO] paragraphs."""
    overall = tables["overall"].copy()
    out: List[str] = [
        "# OPRB report facts (auto-generated by oprb_bench.analysis)",
        "",
        "Raw = strict reference-notebook metrics; plain_* = identical markup stripping for every model.",
        "",
    ]

    ov = overall.sort_values("plain_f1", ascending=False)
    out += [
        "## 1. Overall ranking (sorted by Plain-Text Token F1)",
        "",
        _md_table(
            ov,
            [
                "short_name", "family", "params_label", "n_ok", "error_pct", "trunc_pct",
                "cer", "wer", "precision", "recall", "f1",
                "plain_cer", "plain_wer", "plain_f1",
                "latency_sec", "eval_latency_sec", "weights_gib_est", "peak_vram_gib",
            ],
        ),
    ]

    out += ["## 2. Best model per metric", ""]
    for col, lower in (
        ("cer", True), ("wer", True), ("f1", False),
        ("plain_cer", True), ("plain_wer", True), ("plain_f1", False), ("latency_sec", True),
    ):
        if col not in overall.columns:
            continue
        sub = overall[["short_name", col]].dropna()
        if sub.empty:
            continue
        idx = sub[col].idxmin() if lower else sub[col].idxmax()
        direction = "lower" if lower else "higher"
        out.append(f"- **{col}** ({direction} is better): {sub.loc[idx, 'short_name']} = {float(sub.loc[idx, col]):.4f}")
    out.append("")

    out += [
        "## 3. Text-region vs non-text-region occlusion",
        "",
        "delta = text - nontext (a negative F1 delta means text-region occlusion hurts more).",
        "",
        _md_table(
            overall.sort_values("plain_delta_f1"),
            ["short_name", "text_cer", "nontext_cer", "delta_cer", "plain_text_f1", "plain_nontext_f1", "plain_delta_f1"],
        ),
    ]

    diag = overall[["short_name", "f1", "plain_f1", "cer", "plain_cer", "plain_wer"]].copy()
    diag["markup_penalty_f1"] = diag["plain_f1"] - diag["f1"]
    diag["one_minus_plain_wer"] = 1.0 - diag["plain_wer"]
    diag["order_gap"] = diag["plain_f1"] - diag["one_minus_plain_wer"]
    out += [
        "## 4. Markup penalty and reading-order gap",
        "",
        "markup_penalty_f1 = Plain F1 - Raw F1; order_gap = Plain F1 (order-free) - (1 - Plain WER) (order-sensitive).",
        "",
        _md_table(diag, ["short_name", "f1", "plain_f1", "markup_penalty_f1", "cer", "plain_cer", "one_minus_plain_wer", "order_gap"]),
    ]

    by_group = tables.get("by_group")
    if by_group is not None and not by_group.empty:
        piv = by_group.loc[by_group["category"] == "text"].pivot_table(
            index="short_name", columns="occlusion_group", values="plain_f1", aggfunc="mean"
        )
        out += ["## 5. Text-region Plain F1 by optical occlusion group", "", _md_table(piv.reset_index(), ["short_name"] + list(piv.columns))]

    by_type = tables.get("by_type")
    if by_type is not None and not by_type.empty:
        piv = by_type.loc[by_type["category"] == "text"].pivot_table(
            index="short_name", columns="occlusion_type", values="plain_f1", aggfunc="mean"
        )
        cols = [c for c in OCCLUSION_TYPE_ORDER if c in piv.columns] + [c for c in piv.columns if c not in OCCLUSION_TYPE_ORDER]
        out += ["## 6. Text-region Plain F1 by occlusion type", "", _md_table(piv.reset_index(), ["short_name"] + cols)]

    by_density = tables.get("by_density")
    if by_density is not None and not by_density.empty:
        piv = by_density.loc[by_density["category"] == "text"].pivot_table(
            index="short_name", columns="density", values="plain_f1", aggfunc="mean"
        )
        cols = [c for c in DENSITY_LABEL_ORDER if c in piv.columns]
        piv = piv.reset_index()
        if len(cols) >= 2:
            piv["slope_first_to_last"] = piv[cols[-1]] - piv[cols[0]]
        out += ["## 7. Text-region Plain F1 by occlusion density", "", _md_table(piv, ["short_name"] + cols + ["slope_first_to_last"])]

    eff = overall.dropna(subset=["latency_sec", "plain_f1"]).sort_values("latency_sec")
    frontier: List[str] = []
    best_f1 = -np.inf
    for _, r in eff.iterrows():
        if float(r["plain_f1"]) > best_f1:
            frontier.append(f"{r['short_name']} ({float(r['latency_sec']):.2f}s, F1={float(r['plain_f1']):.3f})")
            best_f1 = float(r["plain_f1"])
    out += [
        "## 8. Accuracy-latency Pareto frontier (Plain F1 vs batch=1 latency)",
        "",
        "Non-dominated models, fastest first: " + (" -> ".join(frontier) if frontier else "--"),
        "",
        "Peak VRAM is NaN for vLLM backends (fixed KV-cache pre-allocation); use weights_gib_est instead.",
        "",
    ]

    path = Path(analysis_dir) / "report_facts.md"
    path.write_text("\n".join(out), encoding="utf-8")
    return path


def run_full_analysis(
    results_root: Path,
    analysis_dir: Path,
    report_dir: Optional[Path] = None,
    dataset_stats_path: Optional[Path] = None,
    rescore: bool = False,
) -> Dict[str, pd.DataFrame]:
    """End-to-end analysis driver producing CSVs, vector PDF figures, LaTeX tables, and qualitative shortlist."""
    analysis_dir = Path(analysis_dir)
    analysis_dir.mkdir(parents=True, exist_ok=True)
    fig_dir = (Path(report_dir) / "figures") if report_dir else (analysis_dir / "figures")
    gen_dir = (Path(report_dir) / "generated") if report_dir else (analysis_dir / "generated")

    dfs, configs = load_model_results(results_root, rescore=rescore)
    if not dfs:
        raise RuntimeError(f"No model results found under {results_root}")

    tables = build_master_tables(dfs, configs)
    for name, df in tables.items():
        df.to_csv(analysis_dir / f"master_{name}.csv", index=False)

    # English diagnostic plots stay under results/analysis; the report's Vietnamese figures are
    # drawn by report_figures.make_report_figures (below) so they are never overwritten here.
    diag_dir = analysis_dir / "figures"
    plot_robustness_combined(
        tables["by_type"], tables["by_density"], diag_dir / "fig_robustness_combined_en.pdf", metric="plain_f1"
    )
    plot_pareto_efficiency(tables["overall"], diag_dir / "fig_pareto_efficiency_en.pdf", metric="plain_f1")
    plot_reading_order_and_markup_diagnostic(
        tables["overall"], analysis_dir / "fig_reading_order_markup_diag.pdf"
    )

    dataset_stats = None
    if dataset_stats_path and Path(dataset_stats_path).exists():
        dataset_stats = json.loads(Path(dataset_stats_path).read_text(encoding="utf-8"))
    generate_latex_tables(
        tables["overall"], dataset_stats, gen_dir,
        dataset_stats_dir=Path(dataset_stats_path).parent if dataset_stats_path else None,
    )
    if dataset_stats_path:
        from .report_figures import make_report_figures

        make_report_figures(analysis_dir, Path(dataset_stats_path).parent, fig_dir)
    mine_qualitative_candidates(dfs, analysis_dir)
    try:
        facts_path = write_report_facts(tables, analysis_dir)
        print(f"  Report facts -> {facts_path}")
    except Exception as exc:  # never let the digest break the main analysis outputs
        print(f"[WARN] report_facts.md generation failed (non-fatal): {exc!r}")

    print(f"[ANALYSIS DONE] Evaluated {len(dfs)} models -> {analysis_dir}")
    print(f"  Figures -> {fig_dir}")
    print(f"  LaTeX tables -> {gen_dir}")
    return tables
