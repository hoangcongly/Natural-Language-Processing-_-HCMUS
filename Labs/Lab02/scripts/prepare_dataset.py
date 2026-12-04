#!/usr/bin/env python3
"""Download OPRB test set (9,000 pages), compute Dataset Statistics, stratified latency subset, and 6-occlusion figure."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from oprb_bench.dataset import (
    build_stratified_latency_subset,
    collect_test_pairs,
    compute_dataset_statistics,
    download_oprb_test,
    render_occlusion_showcase,
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare OPRB test set & Dataset Statistics.")
    parser.add_argument("--data-root", type=Path, default=Path("/tmp/oprb_test"))
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results" / "dataset_stats")
    parser.add_argument("--figure-dir", type=Path, default=ROOT / "report" / "figures")
    parser.add_argument("--latency-subset-size", type=int, default=300)
    parser.add_argument("--skip-download", action="store_true")
    parser.add_argument("--skip-image-dims", action="store_true")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    if not args.skip_download:
        download_oprb_test(args.data_root)

    pairs = collect_test_pairs(args.data_root)
    args.output_dir.mkdir(parents=True, exist_ok=True)

    # Save deterministic manifest
    manifest_path = args.output_dir / "oprb_test_manifest.jsonl"
    with manifest_path.open("w", encoding="utf-8") as f:
        for p in pairs:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
    print(f"[SAVED] Manifest ({len(pairs):,} pages) -> {manifest_path}")

    # Save shared stratified 300-image subset for standardized batch=1 latency benchmarking
    latency_ids = build_stratified_latency_subset(
        pairs, total_samples=args.latency_subset_size, seed=args.seed
    )
    latency_path = args.output_dir / "latency_subset.json"
    latency_path.write_text(json.dumps(latency_ids, indent=2), encoding="utf-8")
    print(f"[SAVED] Stratified latency subset ({len(latency_ids)} pages) -> {latency_path}")

    # Dataset Statistics
    stats = compute_dataset_statistics(
        pairs, args.output_dir, inspect_image_dims=not args.skip_image_dims
    )
    print(json.dumps(stats, indent=2))

    # 2x3 Occlusion visual grid
    fig_path = render_occlusion_showcase(
        pairs, args.figure_dir / "fig_occlusion_grid.pdf", prefer_category="text", seed=args.seed
    )
    print(f"[SAVED] Occlusion showcase figure -> {fig_path}")


if __name__ == "__main__":
    main()
