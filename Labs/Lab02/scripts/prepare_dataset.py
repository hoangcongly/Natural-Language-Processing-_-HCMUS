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
    STATS_VERSION,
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
    parser.add_argument("--force-stats", action="store_true", help="Recompute stats even if dataset_stats.json already exists.")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    if not args.skip_download:
        download_oprb_test(args.data_root)

    pairs = collect_test_pairs(args.data_root)
    args.output_dir.mkdir(parents=True, exist_ok=True)

    stats_file = args.output_dir / "dataset_stats.json"
    latency_path = args.output_dir / "latency_subset.json"
    grid_path = args.figure_dir / "fig_occlusion_grid.pdf"

    if (
        not args.force_stats
        and stats_file.exists()
        and latency_path.exists()
        and grid_path.exists()
    ):
        try:
            prev_lat = json.loads(latency_path.read_text(encoding="utf-8"))
            prev_stats = json.loads(stats_file.read_text(encoding="utf-8"))
            if (
                len(prev_lat) == min(args.latency_subset_size, len(pairs))
                and prev_stats.get("stats_version") == STATS_VERSION
            ):
                print(f"[REUSE] Existing dataset_stats.json, latency_subset.json ({len(prev_lat)}), and {grid_path.name}")
                return
        except Exception:
            pass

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
    # Compact console summary (full stats are in dataset_stats.json)
    print(json.dumps({k: v for k, v in stats.items() if k != "docbank_token_categories"}, indent=2))
    if stats.get("n_pages_empty_gt"):
        print(f"[WARN] {stats['n_pages_empty_gt']} pages have an EMPTY ground truth after parsing!")

    # 2x3 Occlusion visual grid
    fig_path = render_occlusion_showcase(
        pairs, args.figure_dir / "fig_occlusion_grid.pdf", prefer_category="text", seed=args.seed
    )
    print(f"[SAVED] Occlusion showcase figure -> {fig_path}")


if __name__ == "__main__":
    main()
