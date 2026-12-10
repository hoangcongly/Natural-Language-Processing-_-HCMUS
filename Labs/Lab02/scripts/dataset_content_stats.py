#!/usr/bin/env python3
"""Per-category page-content statistics of the OPRB test GT (used for Figure 1b of the report).

Reads the DocBank-style GT files (token, x0, y0, x1, y1, R, G, B, font, label) of
test/text/gt and test/nontext/gt and writes
results/dataset_stats/dataset_content_by_category.csv with, per category:
pages, mean/median/max words, % pages with a figure or table, % pages with an equation,
and % of GT words labelled figure or caption; plus the share of the non-text
placeholders ##LTLine## / ##LTFigure## and the same word statistics without them.

Usage:
    python scripts/dataset_content_stats.py --gt-root /tmp/oprb_test
    (expects <gt-root>/text/gt/*.txt and <gt-root>/nontext/gt/*.txt)
"""

from __future__ import annotations

import argparse
import statistics
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from oprb_bench.metrics import read_gt_records  # noqa: E402


LT_TOKENS = {"##LTLine##", "##LTFigure##"}  # DocBank/pdfminer graphic placeholders, not text


def category_stats(gt_files) -> dict:
    words, words_text, lt_counts, n_figtab, n_eq = [], [], [], 0, 0
    labels: Counter = Counter()
    labels_text: Counter = Counter()
    lt_labels: Counter = Counter()
    for f in gt_files:
        recs = read_gt_records(str(f))
        cats = {r["category"].lower() for r in recs}
        n_lt = sum(r["token"] in LT_TOKENS for r in recs)
        words.append(len(recs))
        lt_counts.append(n_lt)
        words_text.append(len(recs) - n_lt)
        labels.update(r["category"].lower() for r in recs)
        labels_text.update(r["category"].lower() for r in recs if r["token"] not in LT_TOKENS)
        lt_labels.update(r["token"] for r in recs if r["token"] in LT_TOKENS)
        n_figtab += bool(cats & {"figure", "table"})
        n_eq += "equation" in cats
    n = len(words)
    total, total_text = sum(labels.values()), sum(labels_text.values())
    return {
        "pages": n,
        "mean_words": statistics.mean(words),
        "median_words": statistics.median(words),
        "max_words": max(words),
        "pct_pages_figure_or_table": 100.0 * n_figtab / n,
        "pct_pages_equation": 100.0 * n_eq / n,
        "pct_words_figure_or_caption": 100.0 * (labels["figure"] + labels["caption"]) / total,
        # The same statistics without the ##LTLine##/##LTFigure## placeholders (real words only)
        "pct_tokens_lt_placeholder": 100.0 * sum(lt_counts) / total,
        "pct_tokens_ltline": 100.0 * lt_labels["##LTLine##"] / total,
        "pct_tokens_ltfigure": 100.0 * lt_labels["##LTFigure##"] / total,
        "pct_pages_with_lt": 100.0 * sum(c > 0 for c in lt_counts) / n,
        "mean_text_words": statistics.mean(words_text),
        "std_text_words": statistics.pstdev(words_text),
        "median_text_words": statistics.median(words_text),
        "max_text_words": max(words_text),
        "pct_text_words_figure_or_caption": 100.0 * (labels_text["figure"] + labels_text["caption"]) / total_text,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--gt-root", type=Path, default=Path("/tmp/oprb_test"))
    ap.add_argument(
        "--out", type=Path, default=ROOT / "results" / "dataset_stats" / "dataset_content_by_category.csv"
    )
    args = ap.parse_args()
    rows = []
    all_files = []
    for cat in ("text", "nontext"):
        gt_dir = args.gt_root / cat / "gt"
        if not gt_dir.is_dir():
            gt_dir = args.gt_root / cat  # flat layout (tarball extracted directly)
        files = sorted(gt_dir.glob("*.txt"))
        if not files:
            raise SystemExit(f"No GT .txt files under {gt_dir}")
        rows.append({"category": cat, **category_stats(files)})
        all_files += files
    rows.append({"category": "all", **category_stats(all_files)})
    df = pd.DataFrame(rows)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(args.out, index=False)
    print(df.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
