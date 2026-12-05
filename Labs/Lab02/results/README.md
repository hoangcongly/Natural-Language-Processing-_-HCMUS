# Lab02 results — full OPRB test run (9,000 pages × 8 models)

Run on molab (NVIDIA RTX PRO 6000 Blackwell, 96 GB) on 2026-12-04/05, two sessions resumed from the
private HF backup `hoangcongly/oprb-lab02-backups`. Every model scored all 9,000 pages (0 failed pages).

| Path | Content |
|---|---|
| `analysis/master_overall.csv` | One row per model: raw + plain CER/WER/P/R/F1, text vs non-text, latency, truncation |
| `analysis/master_by_{type,group,density}.csv` | Breakdowns used for the robustness figure |
| `analysis/report_facts.md` | Every number used in `report/main.tex`, in readable tables |
| `analysis/qualitative_candidates.json` | Auto-mined qualitative candidates |
| `<model>/per_image_results.jsonl.gz` | Per-page prediction, ground truth and metrics (gzip; `gunzip -k` restores the `.jsonl` read by `scripts/analyze_results.py`) |
| `<model>/latency_benchmark.json`, `run_config.json`, `summary_*.csv` | Batch-1 latency on the shared 300-page subset, run settings, per-group summaries |
| `dataset_stats/` | Dataset statistics, latency subset, page manifest |
| `logs/run_all.log` | Orchestrator log of the final session |
| `run_all_status.json` | Step-by-step status of the final session |

The 133 MB `lab02_all_results.zip` bundle (same content, uncompressed JSONL) exceeds GitHub's 100 MB file
limit; it is kept in the HF backup repo under `bundles/`.
