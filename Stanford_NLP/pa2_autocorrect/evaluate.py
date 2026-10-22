#!/usr/bin/env python3
"""Harness chấm điểm PA2 — thay thế autograder đã chết.

    python3 evaluate.py            # chạy cả 4 model, so với ngưỡng của đề
    python3 evaluate.py --model bigram
    python3 evaluate.py --errors   # ghi 20 câu sai ra NOTES.md
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from common.experiment import ExperimentLog  # noqa: E402
from edit_model import EditModel  # noqa: E402
from holbrook import HolbrookCorpus  # noqa: E402
from language_model import ALL_MODELS  # noqa: E402
from spell_correct import SpellCorrect  # noqa: E402

DATA = Path(__file__).resolve().parent / "data"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--train", default=DATA / "holbrook-tagged-train.dat")
    ap.add_argument("--dev", default=DATA / "holbrook-tagged-dev.dat")
    ap.add_argument("--edits", default=DATA / "count_1edit.txt")
    ap.add_argument("--model", help="chỉ chạy một model (khớp tên không phân biệt hoa thường)")
    ap.add_argument("--errors", action="store_true", help="ghi câu sai vào NOTES.md")
    args = ap.parse_args()

    for path in (args.train, args.dev):
        if not Path(path).exists():
            print(f"[THIẾU DATA] {path}\nXem data/README.md để lấy corpus Holbrook.")
            return 2

    train = HolbrookCorpus(args.train)
    dev = HolbrookCorpus(args.dev)
    print(f"train: {len(train)} câu   dev: {len(dev)} câu "
          f"({len(dev.generate_test_cases())} câu test có đúng 1 lỗi)")

    vocab = train.vocabulary() | dev.vocabulary()
    edit_model = EditModel(args.edits, vocab)

    log = ExperimentLog("pa2_autocorrect")
    print(f"\n{'Model':<24} {'Accuracy':>10} {'Ngưỡng':>9}   Kết quả")
    print("-" * 62)

    exit_code = 0
    for model_cls, threshold in ALL_MODELS:
        if args.model and args.model.lower() not in model_cls.name.lower():
            continue
        try:
            lm = model_cls(train)
            acc, results = SpellCorrect(lm, edit_model).evaluate(dev)
        except NotImplementedError as e:
            print(f"{model_cls.name:<24} {'—':>10} {threshold:>9.2f}   ⬜ chưa cài ({e})")
            exit_code = 1
            continue

        ok = acc >= threshold
        mark = "✅ ĐẠT" if ok else "❌ CHƯA ĐẠT"
        print(f"{model_cls.name:<24} {acc:>10.4f} {threshold:>9.2f}   {mark}")
        if not ok:
            exit_code = 1

        if args.errors:
            log.record(model_cls.name, accuracy=acc)
            log.dump_errors(
                [str(r).replace("\n", " | ") for r in results if not r.is_correct],
                title=f"Error analysis — {model_cls.name}",
            )

    print("-" * 62)
    print("Nhắc: Custom phải >= Stupid Backoff, nếu không thì bạn chưa thực sự cải tiến.")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
