#!/usr/bin/env python3
"""Harness chấm điểm PA1 — thay thế autograder Coursera đã chết.

    python3 evaluate.py                       # chạy trên data/dev + data/devGOLD
    python3 evaluate.py <dev_dir> <gold_file> # chạy trên data khác
    python3 evaluate.py --all                 # in đầy đủ, không cắt bớt

MỤC TIÊU: cả False Positives lẫn False Negatives đều về 0.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common.experiment import ExperimentLog  # noqa: E402
from common.metrics import print_prf_report  # noqa: E402
from spamlord import load_gold, process_dir  # noqa: E402


def main(argv: list[str]) -> int:
    here = Path(__file__).resolve().parent
    show_all = "--all" in argv
    args = [a for a in argv if not a.startswith("--")]

    dev_dir = Path(args[0]) if args else here / "data" / "dev"
    gold_file = Path(args[1]) if len(args) > 1 else here / "data" / "devGOLD"

    if not dev_dir.exists() or not gold_file.exists():
        print(f"[THIẾU DATA] {dev_dir} hoặc {gold_file} không tồn tại.")
        print("Xem data/README.md để biết cách lấy dev set đầy đủ.")
        return 2

    predicted = process_dir(dev_dir)
    gold = load_gold(gold_file)

    result = print_prf_report(
        predicted, gold, limit=0 if show_all else 20, label=f"PA1 Spamlord — {dev_dir.name}"
    )

    ok = result.fp == 0 and result.fn == 0
    print("=" * 60)
    if ok:
        print("✅ ĐẠT — không còn false positive hay false negative.")
        print("   Bước tiếp: test set ẩn có kiểu che giấu khác. Hãy tự tìm")
        print("   thêm biến thể trên web rồi bổ sung vào dev set của bạn.")
    else:
        print(f"❌ CHƯA ĐẠT — còn {result.fp} false positive, {result.fn} false negative.")
        print("   Sửa false positive TRƯỚC (chúng thường do pattern quá tham).")
    print("=" * 60)

    if "--log" in argv:
        log = ExperimentLog("pa1_spamlord")
        log.record(f"run on {dev_dir.name}", precision=result.precision,
                   recall=result.recall, f1=result.f1)
        errors = [("FP",) + t for t in sorted(set(predicted) - set(gold))]
        errors += [("FN",) + t for t in sorted(set(gold) - set(predicted))]
        log.dump_errors(errors)

    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
