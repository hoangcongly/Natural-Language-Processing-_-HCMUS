#!/usr/bin/env python3
"""Harness chấm điểm PA4 — F1 trên SPAN thực thể.

    python3 evaluate.py                # train + đánh giá
    python3 evaluate.py --greedy       # so sánh Viterbi vs giải mã tham lam
    python3 evaluate.py --errors       # ghi lỗi vào NOTES.md
    python3 evaluate.py --ablate       # chạy ablation, cần bạn tự khai nhóm feature
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from common.experiment import ExperimentLog  # noqa: E402
from common.metrics import prf_from_sets  # noqa: E402
from conll import LABELS, extract_entities, read_conll  # noqa: E402
from feature_factory import FeatureFactory  # noqa: E402
from memm import MEMM  # noqa: E402

DATA = Path(__file__).resolve().parent / "data"


def evaluate(model: MEMM, sentences, *, greedy: bool = False):
    predicted, gold, errors = set(), set(), []
    for idx, (words, labels) in enumerate(sentences):
        guess = model.greedy_decode(words) if greedy else model.decode(words)
        p = {(idx,) + s for s in extract_entities(words, guess)}
        g = {(idx,) + s for s in extract_entities(words, labels)}
        predicted |= p
        gold |= g
        for span in (p - g) | (g - p):
            _, start, end, _ = span
            tag = "FP" if span in p - g else "FN"
            errors.append(f"{tag}: ...{' '.join(words[max(0,start-2):end+2])}... "
                          f"→ '{' '.join(words[start:end])}'")
    return prf_from_sets(predicted, gold), errors


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--train", default=DATA / "train.conll")
    ap.add_argument("--test", default=DATA / "test.conll")
    ap.add_argument("--greedy", action="store_true")
    ap.add_argument("--errors", action="store_true")
    ap.add_argument("--epochs", type=int, default=12)
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    for path in (args.train, args.test):
        if not Path(path).exists():
            print(f"[THIẾU DATA] {path}\nXem data/README.md.")
            return 2

    train = read_conll(args.train)
    test = read_conll(args.test)
    print(f"train: {len(train)} câu   test: {len(test)} câu")

    ff = FeatureFactory()
    n_feats = len(ff.compute_features(train[0][0], "O", 0))
    print(f"feature/token: {n_feats}" + ("   ⚠️  mới chỉ có baseline!" if n_feats <= 3 else ""))

    model = MEMM(LABELS, ff, epochs=args.epochs)
    print("\nĐang huấn luyện...")
    model.train(train, verbose=not args.quiet)

    print("\n--- Viterbi ---")
    result, errors = evaluate(model, test)
    print(f"  {result}")

    if args.greedy:
        print("\n--- Greedy (để so sánh) ---")
        greedy_result, _ = evaluate(model, test, greedy=True)
        print(f"  {greedy_result}")
        print(f"\n  Viterbi hơn greedy: {result.f1 - greedy_result.f1:+.4f} F1")
        print("  → Nếu chênh lệch ~0, feature của bạn chưa tận dụng prevLabel.")

    if args.errors:
        log = ExperimentLog("pa4_ner")
        log.record(f"{n_feats} feature/token", precision=result.precision,
                   recall=result.recall, f1=result.f1)
        log.dump_errors(errors)

    print("\n" + "=" * 62)
    if n_feats <= 3:
        print("⬜ Bạn mới chạy BASELINE. Thêm feature vào feature_factory.py.")
        print("   Thêm MỘT nhóm mỗi lần, ghi F1 trước/sau vào NOTES.md.")
    else:
        print("Ghi kết quả vào bảng ablation trong NOTES.md rồi thêm nhóm tiếp theo.")
    print("=" * 62)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
