#!/usr/bin/env python3
"""Harness chấm điểm PA6 — labeled F1 trên thành phần cú pháp.

    python3 evaluate.py --data miniTest        # LÀM CÁI NÀY TRƯỚC
    python3 evaluate.py --data masc
    python3 evaluate.py --data masc --baseline # parser baseline để đối chiếu
    python3 evaluate.py --data masc --markov 2 # bật vertical markovization
    python3 evaluate.py --data masc --max-length 20
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from common.experiment import ExperimentLog  # noqa: E402
from common.metrics import prf_from_sets  # noqa: E402
from cky_parser import BaselineParser, CKYParser  # noqa: E402
from tree_annotations import TreeAnnotations  # noqa: E402
from trees import Tree, read_trees, render  # noqa: E402

DATA = Path(__file__).resolve().parent / "data"


def evaluate(parser, gold_trees: list[Tree], *, max_length: int, verbose: bool = False):
    predicted, gold, errors = set(), set(), []
    n_parsed = 0
    start = time.time()

    for idx, gold_tree in enumerate(gold_trees):
        words = gold_tree.get_yield()
        if len(words) > max_length:
            continue
        try:
            guess = parser.get_best_parse(words)
        except NotImplementedError:
            raise
        except Exception as e:                      # parser thất bại trên câu này
            errors.append(f"[lỗi] {' '.join(words)} :: {e}")
            continue
        n_parsed += 1
        p = {(idx,) + c for c in guess.constituents()}
        g = {(idx,) + c for c in gold_tree.constituents()}
        predicted |= p
        gold |= g
        if verbose:
            print(f"\ncâu   : {' '.join(words)}")
            print(f"đoán  : {render(guess)}")
            print(f"gold  : {render(gold_tree)}")
            print("khớp chính xác ✅" if render(guess) == render(gold_tree) else "khác gold")
        if p != g:
            errors.append(f"{' '.join(words[:12])}... thiếu={sorted(g-p)[:3]} thừa={sorted(p-g)[:3]}")

    elapsed = time.time() - start
    return prf_from_sets(predicted, gold), errors, n_parsed, elapsed


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="miniTest", choices=["miniTest", "masc"])
    ap.add_argument("--path", default=str(DATA))
    ap.add_argument("--baseline", action="store_true")
    ap.add_argument("--markov", type=int, default=1, help="bậc vertical markovization (1 hoặc 2)")
    ap.add_argument("--max-length", type=int, default=20)
    ap.add_argument("--split", default=None, help="miniTest: test | masc: devtest hoặc test")
    ap.add_argument("--errors", action="store_true")
    args = ap.parse_args()

    root = Path(args.path) / args.data
    split = args.split or ("test" if args.data == "miniTest" else "devtest")
    train_path, test_path = root / "train.trees", root / f"{split}.trees"
    for p in (train_path, test_path):
        if not p.exists():
            print(f"[THIẾU DATA] {p}\nXem data/README.md.")
            return 2

    TreeAnnotations.VERTICAL_ORDER = args.markov
    train_trees = read_trees(train_path)
    test_trees = read_trees(test_path)
    verbose = args.data == "miniTest"

    print(f"data={args.data}  split={split}  train={len(train_trees)}  test={len(test_trees)}")
    print(f"vertical markovization: bậc {args.markov}"
          + ("  (parent annotation BẬT)" if args.markov > 1 else ""))

    parser = BaselineParser() if args.baseline else CKYParser()
    print(f"parser: {type(parser).__name__}")

    try:
        parser.train(train_trees)
        if getattr(parser, "grammar", None):
            print(f"        {parser.grammar}")
        result, errors, n, elapsed = evaluate(
            parser, test_trees, max_length=args.max_length, verbose=verbose
        )
    except NotImplementedError as e:
        print(f"\n⬜ chưa cài: {e}")
        print("   3 chỗ TODO: cky_parser.py #1 #2, tree_annotations.py #3")
        return 1

    print("\n" + "=" * 62)
    print(f"parse được : {n} câu trong {elapsed:.1f}s  ({elapsed/max(n,1)*1000:.0f} ms/câu)")
    print(f"{result}")

    if args.data == "miniTest":
        exact = all(
            render(parser.get_best_parse(t.get_yield())) == render(t)
            for t in test_trees
            if len(t.get_yield()) <= args.max_length
        )
        print("✅ ĐẠT — khớp chính xác cây gold." if exact
              else "❌ CHƯA ĐẠT — miniTest phải khớp CHÍNH XÁC trước khi sang MASC.")
        print("=" * 62)
        return 0 if exact else 1

    ExperimentLog.check_threshold("F1", result.f1, 0.75)
    print("=" * 62)

    if args.errors:
        log = ExperimentLog("pa6_cky")
        log.record(f"{args.data}/{split}, markov={args.markov}",
                   precision=result.precision, recall=result.recall, f1=result.f1)
        log.dump_errors(errors)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
