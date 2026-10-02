#!/usr/bin/env python3
"""Harness chấm điểm PA7 — đối chiếu với data/solutions.txt.

    python3 evaluate.py                    # chạy 5 query dev, chấm 4 phần
    python3 evaluate.py "my own query"     # chạy query tự do
    python3 evaluate.py --jaccard          # xem baseline Jaccard để so sánh
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from common.metrics import prf_from_sets  # noqa: E402
from ir_system import IRSystem  # noqa: E402

DATA = Path(__file__).resolve().parent / "data"
TOL = 1e-4


def load_solutions(path: Path) -> dict:
    """Đọc solutions.txt thành dict lồng nhau."""
    sols: dict[str, dict] = {}
    current = None
    section = None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("Query: "):
            current = line[len("Query: "):]
            sols[current] = {"boolean": [], "tfidf": {}, "cosine": [], "probe": None}
        elif line.startswith("Boolean: "):
            sols[current]["boolean"] = line[len("Boolean: "):].split()
        elif line.startswith("TFIDF-probe-doc: "):
            sols[current]["probe"] = line[len("TFIDF-probe-doc: "):].strip()
            section = "tfidf"
        elif line.startswith("Cosine:"):
            section = "cosine"
        elif line.startswith("  ") and current:
            if section == "tfidf":
                m = re.match(r"\s+tfidf\[(.+?)\] = ([-\d.eE+]+)", line)
                if m:
                    sols[current]["tfidf"][m.group(1)] = float(m.group(2))
            elif section == "cosine" and "\t" in line:
                title, score = line.strip().split("\t")
                sols[current]["cosine"].append((title, float(score)))
    return sols


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("query", nargs="*", help="query tự do (bỏ trống = dùng queries.txt)")
    ap.add_argument("--jaccard", action="store_true")
    args = ap.parse_args()

    ir = IRSystem()
    ir.read_data(DATA / "RiderHaggard" / "raw")
    print(f"corpus: {len(ir.documents)} document, {len(ir.vocab)} từ khác nhau")

    # --- phần 1+3: xây index và tf-idf -----------------------------------
    stage = {"index": False, "boolean": False, "tfidf": False, "cosine": False}
    try:
        ir.index()
        stage["index"] = True
    except NotImplementedError as e:
        print(f"\n⬜ #1 index(): {e}")
    try:
        ir.compute_tfidf()
        stage["tfidf"] = True
    except NotImplementedError as e:
        print(f"⬜ #3 compute_tfidf(): {e}")

    # --- query tự do ------------------------------------------------------
    if args.query:
        q = ir.process_query(" ".join(args.query))
        print(f"\nquery: {' '.join(q)}")
        fn = ir.jaccard_retrieve if args.jaccard else ir.rank_retrieve
        for doc, score in fn(q)[:10]:
            print(f"  {score:8.4f}  {ir.titles[doc]}")
        return 0

    sol_path = DATA / "solutions.txt"
    if not sol_path.exists():
        print("[THIẾU] data/solutions.txt — chạy: python3 make_solutions.py")
        return 2
    sols = load_solutions(sol_path)

    n_bool_ok = n_tfidf_ok = n_cos_ok = 0
    total = len(sols)

    for query, gold in sols.items():
        print(f"\n===== {query} =====")
        terms = ir.process_query(query)

        # --- #2 boolean ---
        if stage["index"]:
            try:
                got = [ir.titles[i] for i in ir.boolean_retrieve(terms)]
                stage["boolean"] = True
                r = prf_from_sets(got, gold["boolean"])
                ok = set(got) == set(gold["boolean"])
                n_bool_ok += ok
                print(f"  boolean : {'✅' if ok else '❌'}  {r}")
                if not ok:
                    print(f"            thiếu: {sorted(set(gold['boolean']) - set(got))[:5]}")
                    print(f"            thừa : {sorted(set(got) - set(gold['boolean']))[:5]}")
            except NotImplementedError:
                print("  boolean : ⬜ chưa cài")

        # --- #3 tf-idf ---
        if stage["tfidf"] and gold["probe"] in ir.titles:
            probe = ir.titles.index(gold["probe"])
            try:
                diffs = {
                    t: (ir.get_tfidf(t, probe), expect)
                    for t, expect in gold["tfidf"].items()
                }
                ok = all(abs(a - b) < TOL for a, b in diffs.values())
                n_tfidf_ok += ok
                print(f"  tf-idf  : {'✅' if ok else '❌'}  (doc {gold['probe']})")
                for t, (got, expect) in diffs.items():
                    if abs(got - expect) >= TOL:
                        print(f"            {t}: được {got:.6f}, cần {expect:.6f}")
            except NotImplementedError:
                print("  tf-idf  : ⬜ chưa cài")

        # --- #4 cosine ---
        try:
            ranked = ir.rank_retrieve(terms)[:10]
            stage["cosine"] = True
            got_titles = [ir.titles[d] for d, _ in ranked]
            want_titles = [t for t, _ in gold["cosine"]]
            order_ok = got_titles == want_titles
            score_ok = all(
                abs(s - gold["cosine"][i][1]) < TOL for i, (_, s) in enumerate(ranked)
            ) if len(ranked) == len(gold["cosine"]) else False
            n_cos_ok += order_ok and score_ok
            mark = "✅" if (order_ok and score_ok) else "❌"
            print(f"  cosine  : {mark}  thứ tự {'khớp' if order_ok else 'LỆCH'}, "
                  f"giá trị {'khớp' if score_ok else 'LỆCH'}")
            if not order_ok:
                print(f"            được: {got_titles[:5]}")
                print(f"            cần : {want_titles[:5]}")
            elif not score_ok and ranked:
                print(f"            top1 được {ranked[0][1]:.6f}, cần {gold['cosine'][0][1]:.6f}")
                print("            ⚠️  Kiểm tra: query có nhân idf không? ĐỀ BÀI CẤM.")
        except NotImplementedError:
            print("  cosine  : ⬜ chưa cài")

    print("\n" + "=" * 62)
    print(f"  #1 inverted index   : {'✅' if stage['index'] else '⬜'}")
    print(f"  #2 boolean retrieval: {n_bool_ok}/{total} query đúng")
    print(f"  #3 tf-idf           : {n_tfidf_ok}/{total} query đúng")
    print(f"  #4 cosine similarity: {n_cos_ok}/{total} query đúng")
    print("=" * 62)
    return 0 if (n_bool_ok == n_tfidf_ok == n_cos_ok == total) else 1


if __name__ == "__main__":
    raise SystemExit(main())
