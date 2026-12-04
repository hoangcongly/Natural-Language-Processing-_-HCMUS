#!/usr/bin/env python3
"""Aggregate all evaluated models, generate publication figures, LaTeX tables, and qualitative shortlist."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from oprb_bench.analysis import run_full_analysis


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze OPRB evaluation results across all models.")
    parser.add_argument("--results-root", type=Path, default=ROOT / "results")
    parser.add_argument("--analysis-dir", type=Path, default=ROOT / "results" / "analysis")
    parser.add_argument("--report-dir", type=Path, default=ROOT / "report")
    parser.add_argument(
        "--dataset-stats",
        type=Path,
        default=ROOT / "results" / "dataset_stats" / "dataset_stats.json",
    )
    parser.add_argument("--rescore", action="store_true", help="Recompute all metrics from raw predictions.")
    args = parser.parse_args()

    tables = run_full_analysis(
        results_root=args.results_root,
        analysis_dir=args.analysis_dir,
        report_dir=args.report_dir,
        dataset_stats_path=args.dataset_stats,
        rescore=args.rescore,
    )
    cols = [
        "short_name",
        "cer",
        "wer",
        "f1",
        "plain_f1",
        "plain_text_f1",
        "plain_nontext_f1",
        "latency_sec",
    ]
    avail = [c for c in cols if c in tables["overall"].columns]
    print("\n=== MASTER SUMMARY ===")
    print(tables["overall"][avail].to_string(index=False))


if __name__ == "__main__":
    main()
