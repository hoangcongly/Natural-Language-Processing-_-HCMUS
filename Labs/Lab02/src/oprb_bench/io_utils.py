"""Atomic JSONL checkpointing, resume logic, optional HF backup, and instructor CSV export."""

from __future__ import annotations

import gzip
import json
import os
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Set

import pandas as pd


def load_jsonl(path: Path) -> List[dict]:
    """Load records from a JSONL (or gzip-compressed .jsonl.gz) file, skipping any trailing partial line."""
    path = Path(path)
    if not path.exists():
        return []
    records: List[dict] = []
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                print(f"[WARN] Skipping malformed JSONL line {line_no} in {path}")
    return records


def deduplicate_records(records: List[dict], key: str = "sample_id") -> List[dict]:
    """Keep the latest entry per sample_id (preferring status=='ok' over 'error')."""
    by_id: Dict[str, dict] = {}
    for rec in records:
        sid = rec.get(key)
        if sid is None:
            continue
        prev = by_id.get(sid)
        if prev is None or rec.get("status") == "ok" or prev.get("status") != "ok":
            by_id[sid] = rec
    return list(by_id.values())


def load_completed_ids(jsonl_path: Path, retry_errors: bool = True) -> Set[str]:
    """Return set of sample_ids already processed in a JSONL checkpoint."""
    records = deduplicate_records(load_jsonl(jsonl_path))
    if retry_errors:
        return {r["sample_id"] for r in records if r.get("status") == "ok"}
    return {r["sample_id"] for r in records}


class JsonlCheckpointWriter:
    """Append-only O(1) per-image checkpoint writer (fixes O(N^2) CSV rewrite in starter notebook)."""

    def __init__(
        self,
        jsonl_path: Path,
        hf_backup_repo: Optional[str] = None,
        hf_backup_every: int = 500,
    ) -> None:
        self.jsonl_path = Path(jsonl_path)
        self.jsonl_path.parent.mkdir(parents=True, exist_ok=True)
        self.hf_backup_repo = hf_backup_repo or os.environ.get("OPRB_HF_BACKUP_REPO")
        self.hf_backup_every = hf_backup_every
        self._written_since_backup = 0
        self._repo_ready = False
        self._fh = self.jsonl_path.open("a", encoding="utf-8")

    def append(self, record: dict) -> None:
        self._fh.write(json.dumps(record, ensure_ascii=False) + "\n")
        self._fh.flush()
        self._written_since_backup += 1
        if self.hf_backup_repo and self._written_since_backup >= self.hf_backup_every:
            self.backup_to_hf()
            self._written_since_backup = 0

    def append_many(self, records: Iterable[dict]) -> None:
        for rec in records:
            self._fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            self._written_since_backup += 1
        self._fh.flush()
        if self.hf_backup_repo and self._written_since_backup >= self.hf_backup_every:
            self.backup_to_hf()
            self._written_since_backup = 0

    def backup_to_hf(self) -> None:
        if not self.hf_backup_repo:
            return
        try:
            from huggingface_hub import HfApi

            api = HfApi()
            if not self._repo_ready:
                api.create_repo(
                    repo_id=self.hf_backup_repo,
                    repo_type="dataset",
                    private=True,
                    exist_ok=True,
                )
                self._repo_ready = True
            prefix = os.environ.get("OPRB_HF_BACKUP_PREFIX", "").strip("/")
            path_in_repo = "/".join(
                ["checkpoints", *([prefix] if prefix else []), self.jsonl_path.parent.name, self.jsonl_path.name]
            )
            # Row count in the commit title lets progress be monitored remotely from the commit
            # list alone, without downloading the (tens of MB) JSONL.
            with self.jsonl_path.open("rb") as fh:
                n_lines = sum(chunk.count(b"\n") for chunk in iter(lambda: fh.read(1 << 20), b""))
            api.upload_file(
                path_or_fileobj=str(self.jsonl_path),
                path_in_repo=path_in_repo,
                repo_id=self.hf_backup_repo,
                repo_type="dataset",
                commit_message=(
                    f"Checkpoint {self.jsonl_path.parent.name} lines={n_lines} "
                    f"({datetime.now(timezone.utc).isoformat()})"
                ),
            )
            print(f"[BACKUP] Uploaded {self.jsonl_path.name} -> {self.hf_backup_repo}/{path_in_repo}")
        except Exception as exc:
            print(f"[WARN] HF backup failed (non-fatal): {exc!r}")

    def close(self) -> None:
        if not self._fh.closed:
            self._fh.flush()
            self._fh.close()
        if self.hf_backup_repo and self._written_since_backup > 0:
            self.backup_to_hf()
            self._written_since_backup = 0

    def __enter__(self) -> "JsonlCheckpointWriter":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()


def export_model_bundle(
    model_dir: Path,
    results_df: pd.DataFrame,
    run_config: dict,
    make_zip: bool = True,
    write_per_image_csv: bool = True,
) -> Optional[Path]:
    """Export instructor-compatible CSVs, run_config.json, and optional ZIP archive."""
    model_dir.mkdir(parents=True, exist_ok=True)
    if write_per_image_csv:
        results_df.to_csv(model_dir / "per_image_results.csv", index=False)

    ok = results_df.loc[results_df["status"] == "ok"].copy()
    metric_cols = [
        c
        for c in (
            "cer",
            "wer",
            "token_precision",
            "token_recall",
            "token_f1",
            "plain_cer",
            "plain_wer",
            "plain_token_precision",
            "plain_token_recall",
            "plain_token_f1",
            "latency_sec",
        )
        if c in ok.columns
    ]

    def _agg(df: pd.DataFrame, group_by: List[str]) -> pd.DataFrame:
        agg_spec = {"n": ("sample_id", "count")}
        for c in metric_cols:
            agg_spec[f"mean_{c}"] = (c, "mean")
        if "cer" in df.columns:
            agg_spec["median_cer"] = ("cer", "median")
        if "wer" in df.columns:
            agg_spec["median_wer"] = ("wer", "median")
        if "possibly_truncated" in df.columns:
            agg_spec["truncated"] = ("possibly_truncated", "sum")
        return df.groupby(group_by, dropna=False).agg(**agg_spec).reset_index()

    if len(ok) > 0:
        _agg(ok, ["category"]).to_csv(model_dir / "summary_by_category.csv", index=False)
        _agg(ok, ["category", "occlusion_type"]).to_csv(
            model_dir / "summary_by_occlusion_type.csv", index=False
        )
        _agg(ok, ["category", "occlusion_density"]).to_csv(
            model_dir / "summary_by_density.csv", index=False
        )
        if "occlusion_group" in ok.columns:
            _agg(ok, ["category", "occlusion_group"]).to_csv(
                model_dir / "summary_by_occlusion_group.csv", index=False
            )

    (model_dir / "run_config.json").write_text(
        json.dumps(run_config, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    if make_zip:
        zip_path = Path(shutil.make_archive(str(model_dir), "zip", root_dir=model_dir))
        return zip_path
    return None
