#!/usr/bin/env python3
"""Redraw the three Vietnamese report figures from results/ (no model run needed).

Run scripts/analyze_results.py first (it writes results/analysis/master_*.csv and also calls
this step); use this script alone to restyle the figures without recomputing tables.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from oprb_bench.report_figures import make_report_figures  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--analysis-dir", type=Path, default=ROOT / "results" / "analysis")
    ap.add_argument("--dataset-dir", type=Path, default=ROOT / "results" / "dataset_stats")
    ap.add_argument("--fig-dir", type=Path, default=ROOT / "report" / "figures")
    args = ap.parse_args()
    make_report_figures(args.analysis_dir, args.dataset_dir, args.fig_dir)
    print(f"Figures written to {args.fig_dir}")


if __name__ == "__main__":
    main()
