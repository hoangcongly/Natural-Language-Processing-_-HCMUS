#!/usr/bin/env python3
"""Recompute the plain-text track (plain_*) for saved predictions, without re-running any model.

Every results/<model>/per_image_results.jsonl(.gz) already stores the raw model output and the
GT transcript, so the metrics can be recomputed offline after a fix to ``strip_markup``.
Raw metrics (the reference-notebook track) are only re-checked on a sample and never changed.
The per-model summary CSVs and the ``overall_metrics`` block of run_config.json are rewritten.
"""

from __future__ import annotations

import argparse
import gzip
import json
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from oprb_bench.config import MODEL_ORDER  # noqa: E402
from oprb_bench.io_utils import deduplicate_records, export_model_bundle, load_jsonl  # noqa: E402
from oprb_bench.metrics import compute_dual_metrics, compute_metrics, strip_markup  # noqa: E402

PLAIN_KEYS = {
    "cer": "plain_cer",
    "wer": "plain_wer",
    "token_precision": "plain_token_precision",
    "token_recall": "plain_token_recall",
    "token_f1": "plain_token_f1",
    "pred_words": "plain_pred_words",
}
RAW_KEYS = ("cer", "wer", "token_precision", "token_recall", "token_f1")


def _plain(args):
    gt, pred = args
    m = compute_dual_metrics(gt, pred, normalize_case=True)
    return {new: m[new] for new in PLAIN_KEYS.values()}


def rescore_model(model_dir: Path, workers: int, n_raw_check: int) -> None:
    src = model_dir / "per_image_results.jsonl"
    if not src.exists():
        src = model_dir / "per_image_results.jsonl.gz"
    rows = deduplicate_records(load_jsonl(src))
    ok_idx = [i for i, r in enumerate(rows) if r.get("status") == "ok" and r.get("ground_truth")]

    # Sanity check: the stored raw metrics must be reproducible from the stored texts.
    rng = random.Random(0)
    for i in rng.sample(ok_idx, min(n_raw_check, len(ok_idx))):
        r = rows[i]
        new = compute_dual_metrics(r["ground_truth"], r.get("prediction") or "", normalize_case=True)
        for k in RAW_KEYS:
            if abs(new[k] - float(r[k])) > 1e-9:
                raise RuntimeError(f"{model_dir.name} {r['sample_id']}: raw {k} not reproducible")

    jobs = [(rows[i]["ground_truth"], rows[i].get("prediction") or "") for i in ok_idx]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        results = list(ex.map(_plain, jobs, chunksize=32))
    n_changed = 0
    for i, res in zip(ok_idx, results):
        old = rows[i].get("plain_token_f1")
        new = res["plain_token_f1"]
        if (new is None) != (old is None) or (new is not None and abs(new - float(old)) > 1e-12):
            n_changed += 1
        rows[i].update(res)

    out = model_dir / "per_image_results.jsonl.gz"
    tmp = out.with_suffix(".gz.tmp")
    with gzip.open(tmp, "wt", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    tmp.replace(out)
    if src != out and src.exists():
        src.unlink()

    df = pd.DataFrame(rows)
    ok = df.loc[df["status"] == "ok"]
    cfg_path = model_dir / "run_config.json"
    cfg = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path.exists() else {}
    overall = dict(cfg.get("overall_metrics") or {})
    for col in ("plain_cer", "plain_wer", "plain_token_precision", "plain_token_recall", "plain_token_f1"):
        overall[f"mean_{col}"] = float(pd.to_numeric(ok[col]).mean())  # skips text-less pages
    cfg["overall_metrics"] = overall
    cfg["plain_track_rescored_utc"] = datetime.now(timezone.utc).isoformat()
    export_model_bundle(model_dir, df, cfg, make_zip=False, write_per_image_csv=False)
    print(
        f"{model_dir.name:18s} rescored {len(ok_idx)} pages, plain F1 changed on {n_changed}, "
        f"mean plain F1 = {pd.to_numeric(ok['plain_token_f1']).mean():.4f} "
        f"({int(pd.to_numeric(ok['plain_token_f1']).notna().sum())} pages with text GT)",
        flush=True,
    )


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--results-root", type=Path, default=ROOT / "results")
    ap.add_argument("--models", nargs="*", default=MODEL_ORDER)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--raw-check", type=int, default=200, help="pages per model to re-verify raw metrics")
    args = ap.parse_args()
    for key in args.models:
        d = args.results_root / key
        if d.exists():
            rescore_model(d, args.workers, args.raw_check)


if __name__ == "__main__":
    main()
