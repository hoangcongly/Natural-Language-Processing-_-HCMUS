"""Nhật ký thí nghiệm — công cụ thực thi kỷ luật "làm bài bản".

Quy tắc #2 và #4 trong README: mỗi thay đổi phải ghi lại delta, và mỗi PA
phải có error analysis. Module này tự động hoá phần ghi chép.

Cách dùng trong code PA của bạn:

    from common.experiment import ExperimentLog

    log = ExperimentLog("pa3_sentiment")
    log.record("NB + add-1, raw tokens", accuracy=0.812)
    log.record("+ binarized counts", accuracy=0.831)
    log.dump_errors(wrong_examples, limit=20)

Kết quả được append vào pa3_sentiment/NOTES.md — bạn không phải gõ tay
bảng markdown nữa, nên không có cớ để bỏ qua bước này.
"""

from __future__ import annotations

import datetime as _dt
import json
from pathlib import Path
from typing import Any, Iterable

from .corpus import project_root


class ExperimentLog:
    def __init__(self, pa_dir: str, *, notes_file: str = "NOTES.md"):
        self.dir = project_root() / pa_dir
        self.notes = self.dir / notes_file
        self.jsonl = self.dir / ".experiments.jsonl"
        self._last: dict[str, float] | None = None

    # -- ghi kết quả ------------------------------------------------------

    def record(self, description: str, **metrics: float) -> None:
        """Ghi một dòng kết quả, tự tính delta so với lần record trước."""
        stamp = _dt.datetime.now().strftime("%Y-%m-%d %H:%M")
        deltas = {}
        if self._last:
            for k, v in metrics.items():
                if k in self._last:
                    deltas[k] = v - self._last[k]

        metric_str = "  ".join(f"{k}={v:.4f}" for k, v in metrics.items())
        delta_str = "  ".join(f"Δ{k}={d:+.4f}" for k, d in deltas.items()) or "—"

        self.dir.mkdir(parents=True, exist_ok=True)
        header_needed = not self.notes.exists() or "| # | Thay đổi |" not in self.notes.read_text(
            encoding="utf-8"
        )
        with self.notes.open("a", encoding="utf-8") as f:
            if header_needed:
                f.write("\n## Nhật ký thí nghiệm\n\n")
                f.write("| Thời điểm | Thay đổi | Kết quả | Delta |\n")
                f.write("|---|---|---|---|\n")
            f.write(f"| {stamp} | {description} | {metric_str} | {delta_str} |\n")

        with self.jsonl.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": stamp, "desc": description, **metrics}) + "\n")

        print(f"[log] {description}: {metric_str}  ({delta_str})")
        self._last = dict(metrics)

    # -- error analysis ---------------------------------------------------

    def dump_errors(
        self, errors: Iterable[Any], *, limit: int = 20, title: str = "Error analysis"
    ) -> None:
        """Ghi `limit` lỗi sai ra NOTES.md để bạn ĐỌC TAY và phân loại.

        Đây là bước không thể tự động hoá — công cụ chỉ đặt sẵn mẫu, phần
        phân loại nguyên nhân bạn phải tự viết vào.
        """
        errors = list(errors)
        stamp = _dt.datetime.now().strftime("%Y-%m-%d %H:%M")
        self.dir.mkdir(parents=True, exist_ok=True)
        with self.notes.open("a", encoding="utf-8") as f:
            f.write(f"\n### {title} — {stamp} ({len(errors)} lỗi, hiện {min(limit, len(errors))})\n\n")
            for i, err in enumerate(errors[:limit], 1):
                f.write(f"{i}. `{err}`\n")
            f.write("\n**Phân loại nguyên nhân (tự điền):**\n\n")
            f.write("- [ ] nguyên nhân A — ?/20\n")
            f.write("- [ ] nguyên nhân B — ?/20\n\n")
        print(f"[log] đã ghi {min(limit, len(errors))} lỗi vào {self.notes}")

    # -- so với ngưỡng chuẩn của đề ---------------------------------------

    @staticmethod
    def check_threshold(name: str, value: float, target: float, *, higher_is_better: bool = True) -> bool:
        ok = value >= target if higher_is_better else value <= target
        arrow = "≥" if higher_is_better else "≤"
        mark = "✅ ĐẠT" if ok else "❌ CHƯA ĐẠT"
        print(f"  {mark}  {name}: {value:.4f}  (mục tiêu {arrow} {target:.4f})")
        return ok
