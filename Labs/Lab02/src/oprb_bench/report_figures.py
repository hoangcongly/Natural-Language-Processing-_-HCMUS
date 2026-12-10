"""Vietnamese vector figures used in report/main.tex (Figures 1-3).

All three figures read only files under results/ (master_*.csv written by analysis.py and
results/dataset_stats/*), so they can be regenerated offline:

    python scripts/make_report_figures.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from .config import MODEL_ORDER, MODEL_REGISTRY  # noqa: E402

FAMILY_COLORS = {"OCR Model": "#0072B2", "Specialized OCR-VLM": "#D55E00", "General VLM": "#009E73"}
FAMILY_MARKERS = {"OCR Model": "s", "Specialized OCR-VLM": "o", "General VLM": "^"}
FAMILY_LABELS = {"OCR Model": "Mô hình OCR", "Specialized OCR-VLM": "OCR-VLM chuyên biệt", "General VLM": "VLM đa dụng"}
LINESTYLES = ["-", "--", ":"]

TYPE_ORDER = ["Through_Stamp", "Through_Dust", "Black_Ink", "Sim", "White_Whitener", "White_Burnt"]
TYPE_LABELS_VI = {
    "Through_Stamp": "Con dấu\n(Stamp)",
    "Through_Dust": "Bụi mờ\n(Dust)",
    "Black_Ink": "Vết mực\n(Ink)",
    "Sim": "Nét gạch\n(Sim)",
    "White_Whitener": "Bút xóa\n(Whitener)",
    "White_Burnt": "Vết cháy\n(Burnt)",
}
GROUPS_VI = [("Xuyên thấu", 0, 2), ("Tối đục", 2, 4), ("Sáng đục", 4, 6)]
DENSITY_ORDER = ["0.5%", "1.0%", "2.0%"]

COL_W = 3.50  # inches, one column of the two-column A4 layout
FULL_W = 7.25  # inches, full text width


def _style() -> None:
    plt.rcParams.update(
        {
            "font.family": "Arial",
            "font.size": 7.5,
            "axes.titlesize": 8,
            "axes.titleweight": "bold",
            "axes.labelsize": 7.5,
            "xtick.labelsize": 7,
            "ytick.labelsize": 7,
            "legend.fontsize": 6.8,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": False,
            "pdf.fonttype": 42,
            "savefig.bbox": "tight",
            "savefig.pad_inches": 0.02,
        }
    )


def _fmt_int(x: float) -> str:
    return f"{int(round(x)):,}"


def plot_dataset_profile(dataset_dir: Path, out: Path) -> None:
    """Fig. 1: (a) pages per occlusion type x density; (b) page content incl. the share of
    non-text ##LTLine##/##LTFigure## placeholders in the GT; (c) page length in real words."""
    _style()
    txd = pd.read_csv(dataset_dir / "dataset_type_x_density.csv").set_index("occlusion_type")
    content = pd.read_csv(dataset_dir / "dataset_content_by_category.csv").set_index("category")

    fig = plt.figure(figsize=(COL_W, 3.6))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.25, 1.0], width_ratios=[1.6, 1.0], hspace=0.62, wspace=0.40)

    # (a) stacked horizontal bars
    ax = fig.add_subplot(gs[0, :])
    dens_cols = ["0.5%", "1.0%", "2.0%", "n/a"]
    dens_colors = ["#9ECAE1", "#2A9DC4", "#08306B", "#BDBDBD"]
    dens_names = ["0.5%", "1.0%", "2.0%", "Không nhãn"]
    ylabels = [TYPE_LABELS_VI[t].replace("\n", " ") for t in TYPE_ORDER]
    y = np.arange(len(TYPE_ORDER))[::-1]
    left = np.zeros(len(TYPE_ORDER))
    for col, color, name in zip(dens_cols, dens_colors, dens_names):
        vals = txd.loc[TYPE_ORDER, col].to_numpy(dtype=float)
        ax.barh(y, vals, left=left, color=color, height=0.68, label=name, edgecolor="white", linewidth=0.4)
        left += vals
    for yi, tot in zip(y, left):
        ax.text(tot + 18, yi, _fmt_int(tot), va="center", fontsize=6.8, fontweight="bold")
    for sep in (1.5, 3.5):
        ax.axhline(sep, color="#999999", lw=0.6, ls="--")
    for name, a, b in GROUPS_VI:
        ax.text(1745, y[a] - (b - a - 1) / 2, name, ha="left", va="center", fontsize=6.6, style="italic",
                color="#444444")
    ax.set_yticks(y, ylabels)
    ax.set_xlim(0, 2020)
    ax.set_xticks([0, 500, 1000, 1500], ["0", "500", "1,000", "1,500"])
    ax.set_xlabel("Số trang")
    ax.set_title("(a) Số trang theo loại và mật độ che khuất", loc="left", pad=15)
    ax.legend(ncol=4, loc="lower left", bbox_to_anchor=(0.0, 1.0), frameon=False, handlelength=1.0,
              columnspacing=0.9, borderaxespad=0.15)

    cat_colors = {"text": "#0072B2", "nontext": "#D55E00"}
    cat_names = {"text": "text", "nontext": "nontext"}

    # (b) content percentages
    ax = fig.add_subplot(gs[1, 0])
    metrics = [
        ("pct_pages_figure_or_table", "Trang có\nhình/bảng"),
        ("pct_text_words_figure_or_caption", "Từ trong\nhình/chú\nthích"),
        ("pct_tokens_lt_placeholder", "Ký hiệu\n##LT##\ntrong GT"),
    ]
    x = np.arange(len(metrics))
    w = 0.38
    for k, cat in enumerate(["text", "nontext"]):
        vals = [content.loc[cat, m] for m, _ in metrics]
        bars = ax.bar(x + (k - 0.5) * w, vals, w, color=cat_colors[cat], label=cat_names[cat])
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 2, f"{v:.1f}%" if v < 99.95 else "100%",
                    ha="center", va="bottom", fontsize=5.9, color=cat_colors[cat], fontweight="bold")
    ax.set_xticks(x, [m[1] for m in metrics], fontsize=6.2)
    ax.set_ylim(0, 118)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_ylabel("%")
    ax.set_title("(b) Nội dung trang", loc="left")
    ax.legend(loc="upper right", bbox_to_anchor=(1.0, 0.97), frameon=False, fontsize=6.6, handlelength=1.0)

    # (c) words per page: median and mean
    ax = fig.add_subplot(gs[1, 1])
    metrics = [("median_text_words", "Trung vị"), ("mean_text_words", "Trung bình")]
    x = np.arange(len(metrics))
    for k, cat in enumerate(["text", "nontext"]):
        vals = [content.loc[cat, m] for m, _ in metrics]
        bars = ax.bar(x + (k - 0.5) * w, vals, w, color=cat_colors[cat])
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 15, _fmt_int(v), ha="center", va="bottom",
                    fontsize=6.3, color=cat_colors[cat], fontweight="bold")
    ax.set_xticks(x, [m[1] for m in metrics])
    ax.set_ylim(0, 680)
    ax.set_yticks([0, 200, 400, 600])
    ax.set_ylabel("Số từ/trang")
    ax.set_title("(c) Độ dài trang", loc="left")

    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out)
    plt.close(fig)


def plot_robustness(by_type: pd.DataFrame, by_density: pd.DataFrame, out: Path) -> None:
    """Fig. 2: text-region Plain F1 by occlusion type (heatmap) and by density (lines)."""
    _style()
    bt = by_type[by_type["category"] == "text"]
    bd = by_density[by_density["category"] == "text"]
    keys = [k for k in MODEL_ORDER if k in set(bt["model_key"])]
    names = [MODEL_REGISTRY[k].short_name for k in keys]
    mat = (
        bt.pivot_table(index="model_key", columns="occlusion_type", values="plain_f1")
        .loc[keys, TYPE_ORDER]
        .to_numpy()
    )

    fig = plt.figure(figsize=(6.75, 2.6))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.5, 1.0], wspace=0.36)

    ax = fig.add_subplot(gs[0, 0])
    vmin, vmax = 0.50, 0.82
    im = ax.imshow(mat, cmap="YlGnBu", vmin=vmin, vmax=vmax, aspect="auto")
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            v = mat[i, j]
            ax.text(j, i, f"{v:.3f}", ha="center", va="center", fontsize=6.6,
                    color="white" if (v - vmin) / (vmax - vmin) > 0.55 else "black", fontweight="bold")
    ax.set_yticks(range(len(names)), names)
    ax.set_xticks(range(len(TYPE_ORDER)), [TYPE_LABELS_VI[t] for t in TYPE_ORDER], fontsize=6.6)
    for sep in (1.5, 3.5):
        ax.axvline(sep, color="white", lw=2.2)
    for name, a, b in GROUPS_VI:
        ax.text((a + b - 1) / 2, -0.75, name, ha="center", va="bottom", fontsize=7, fontweight="bold",
                color="#333333")
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    cb = fig.colorbar(im, ax=ax, fraction=0.035, pad=0.015)
    cb.ax.tick_params(labelsize=6.3)
    ax.set_title("(a) Plain F1 theo loại che khuất (vùng text)", loc="left", pad=14)

    ax = fig.add_subplot(gs[0, 1])
    fam_count: dict = {}
    for k in keys:
        spec = MODEL_REGISTRY[k]
        sub = bd[bd["model_key"] == k].set_index("density").reindex(DENSITY_ORDER)
        i = fam_count.get(spec.family, 0)
        fam_count[spec.family] = i + 1
        ax.plot(DENSITY_ORDER, sub["plain_f1"].to_numpy(), color=FAMILY_COLORS[spec.family],
                ls=LINESTYLES[i % 3], marker=FAMILY_MARKERS[spec.family], ms=3.6, lw=1.4, label=spec.short_name)
    ax.set_ylabel("Plain F1")
    ax.set_xlabel("Mật độ diện tích che khuất")
    ax.grid(axis="y", alpha=0.3, ls="--", lw=0.5)
    ax.set_ylim(0.48, 0.83)
    ax.legend(ncol=1, loc="center left", bbox_to_anchor=(1.01, 0.5), frameon=False, fontsize=6.4,
              handlelength=3.0, labelspacing=0.55)
    ax.set_title("(b) Plain F1 theo mật độ che khuất", loc="left", pad=14)

    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out)
    plt.close(fig)


# Short labels and offsets (points) chosen so no label touches a marker or the legend.
_PARETO_LABELS = {
    "tesseract": ("Tesseract-5 (0.4M, CPU)", (0, 9), "center"),
    "ppocr_v5": ("PP-OCRv6 (34.5M)", (7, 0), "left"),
    "surya": ("Surya-OCR (760M)", (0, 10), "center"),
    "paddleocr_vl_1_6": ("PaddleOCR-VL (0.9B)", (0, -11), "center"),
    "glm_ocr": ("GLM-OCR (0.9B)", (9, 0), "left"),
    "deepseek_ocr_2": ("DeepSeek-OCR-2 (3B)", (9, 0), "left"),
    "qwen2_5_vl_3b": ("Qwen2.5-VL (3B)", (9, 0), "left"),
    "qwen3_vl_4b": ("Qwen3-VL (4B)", (0, 11), "center"),
}


def plot_pareto(overall: pd.DataFrame, out: Path) -> None:
    """Fig. 3: Plain F1 vs single-image latency (log x), marker size ~ log(params)."""
    _style()
    fig, ax = plt.subplots(figsize=(COL_W, 2.35))
    ov = overall.set_index("model_key")
    for k in [k for k in MODEL_ORDER if k in ov.index]:
        r = ov.loc[k]
        spec = MODEL_REGISTRY[k]
        size = 8 + 24 * np.log10(spec.params_m / 0.1)  # 0.4M -> 22, 34.5M -> 69, 4B -> 119
        ax.scatter(r["latency_sec"], r["plain_f1"], s=size, marker=FAMILY_MARKERS[spec.family],
                   color=FAMILY_COLORS[spec.family], edgecolor="black", linewidth=0.5, zorder=3)
        label, offset, ha = _PARETO_LABELS[k]
        ax.annotate(label, (r["latency_sec"], r["plain_f1"]), xytext=offset, textcoords="offset points",
                    ha=ha, va="center", fontsize=6.3, fontweight="bold" if k == "ppocr_v5" else "normal",
                    zorder=4)
    ax.set_xscale("log")
    ax.set_xlim(0.45, 14)
    ax.set_xticks([0.5, 1, 2, 5, 10], ["0.5", "1", "2", "5", "10"])
    ax.minorticks_off()
    ax.set_ylim(0.50, 0.84)
    ax.set_xlabel("Thời gian xử lý 1 ảnh (giây/trang, thang log)")
    ax.set_ylabel("Plain F1")
    ax.grid(alpha=0.3, ls="--", lw=0.5)
    handles = [
        plt.Line2D([], [], ls="", marker=FAMILY_MARKERS[f], color=FAMILY_COLORS[f], markeredgecolor="black",
                   markeredgewidth=0.5, ms=5, label=FAMILY_LABELS[f])
        for f in FAMILY_COLORS
    ]
    ax.legend(handles=handles, loc="lower right", frameon=True, framealpha=0.9, edgecolor="#CCCCCC",
              title="Cỡ điểm tăng theo số tham số", title_fontsize=6.2, fontsize=6.2)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out)
    plt.close(fig)


def make_report_figures(analysis_dir: Path, dataset_dir: Path, fig_dir: Path) -> None:
    analysis_dir, dataset_dir, fig_dir = Path(analysis_dir), Path(dataset_dir), Path(fig_dir)
    if (dataset_dir / "dataset_content_by_category.csv").exists():
        plot_dataset_profile(dataset_dir, fig_dir / "fig_dataset_profile.pdf")
    else:
        print("[WARN] dataset_content_by_category.csv missing: run scripts/dataset_content_stats.py first")
    plot_robustness(
        pd.read_csv(analysis_dir / "master_by_type.csv"),
        pd.read_csv(analysis_dir / "master_by_density.csv"),
        fig_dir / "fig_robustness_combined.pdf",
    )
    plot_pareto(pd.read_csv(analysis_dir / "master_overall.csv"), fig_dir / "fig_pareto.pdf")
