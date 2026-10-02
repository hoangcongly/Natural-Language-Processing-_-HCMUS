#!/usr/bin/env python3
"""Harness chấm điểm PA3 — 10-fold cross-validation.

    python3 evaluate.py                    # không lọc stop-word
    python3 evaluate.py -f                 # CÓ lọc stop-word
    python3 evaluate.py --both             # chạy cả hai, in bảng so sánh
    python3 evaluate.py --errors           # ghi review phân loại sai vào NOTES.md
    python3 evaluate.py <train_dir> <test_dir>   # train/test riêng, không CV
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from common.experiment import ExperimentLog  # noqa: E402
from common.metrics import BinaryConfusion  # noqa: E402
from naive_bayes import (  # noqa: E402
    POS,
    NaiveBayes,
    TrainSplit,
    cross_validation_splits,
    load_default_stopwords,
    read_examples,
)

DATA = Path(__file__).resolve().parent / "data"
TARGET = 0.81  # con số tham chiếu cho NB unigram trên polarity v2.0


def run_split(split: TrainSplit, filter_stop: bool, stopwords: set[str]):
    clf = NaiveBayes(filter_stop_words=filter_stop, stopwords=stopwords)
    clf.train(split)
    guesses = clf.test(split)
    cm = BinaryConfusion()
    errors = []
    for ex, guess in zip(split.test, guesses):
        cm.add(guess == POS, ex.klass == POS)
        if guess != ex.klass:
            snippet = " ".join(ex.words[:25])
            errors.append(f"gold={ex.klass} guess={guess} :: {snippet}...")
    return cm, errors


def cross_validate(data_dir: Path, filter_stop: bool, stopwords: set[str]):
    splits = cross_validation_splits(data_dir)
    accuracies, all_errors = [], []
    for i, split in enumerate(splits):
        cm, errors = run_split(split, filter_stop, stopwords)
        accuracies.append(cm.accuracy)
        all_errors.extend(errors)
        print(f"  fold {i}: {cm}")
    mean = sum(accuracies) / len(accuracies)
    return mean, accuracies, all_errors


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("dirs", nargs="*", help="[train_dir [test_dir]]")
    ap.add_argument("-f", "--filter", action="store_true", help="lọc stop-word")
    ap.add_argument("--both", action="store_true", help="chạy cả có và không lọc")
    ap.add_argument("--errors", action="store_true", help="ghi lỗi vào NOTES.md")
    args = ap.parse_args()

    data_dir = Path(args.dirs[0]) if args.dirs else DATA / "imdb1"
    if not data_dir.exists():
        print(f"[THIẾU DATA] {data_dir}\nXem data/README.md.")
        return 2

    stopwords = load_default_stopwords()
    if not stopwords:
        print("[cảnh báo] không tìm thấy data/english.stop — lọc stop-word sẽ vô tác dụng")

    log = ExperimentLog("pa3_sentiment")

    # -- chế độ train/test riêng (không CV) -------------------------------
    if len(args.dirs) > 1:
        test_dir = Path(args.dirs[1])
        split = TrainSplit(read_examples(data_dir), read_examples(test_dir))
        cm, errors = run_split(split, args.filter, stopwords)
        print(f"\nheld-out: {cm}")
        return 0

    # -- chế độ cross-validation ------------------------------------------
    modes = [False, True] if args.both else [args.filter]
    results = {}
    try:
        for filter_stop in modes:
            label = "CÓ lọc stop-word" if filter_stop else "KHÔNG lọc stop-word"
            print(f"\n===== 10-fold CV — {label} =====")
            mean, _, errors = cross_validate(data_dir, filter_stop, stopwords)
            results[label] = mean
            print(f"  {'trung bình':<8}: {mean:.4f}")
            log.record(f"NB 10-fold CV — {label}", accuracy=mean)
            if args.errors:
                log.dump_errors(errors, title=f"Error analysis — {label}")
    except NotImplementedError as e:
        print(f"\n⬜ chưa cài: {e}")
        print("   Sửa addExample() và classify() trong naive_bayes.py")
        return 1

    print("\n" + "=" * 62)
    for label, acc in results.items():
        ExperimentLog.check_threshold(label, acc, TARGET)
    if len(results) == 2:
        a, b = results.values()
        delta = b - a
        print(f"\n  Δ do lọc stop-word: {delta:+.4f}")
        print("  → Trả lời trong báo cáo: lọc stop-word có giúp không? VÌ SAO?")
        print("    (Gợi ý: stop-word có mang tín hiệu cảm xúc không? 'not', 'no'...)")
    print("=" * 62)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
