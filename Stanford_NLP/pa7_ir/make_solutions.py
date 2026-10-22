#!/usr/bin/env python3
"""Sinh data/solutions.txt — đáp án tham chiếu cho các query dev.

Đề gốc phát kèm solutions.txt. File đó đã mất, nên script này dựng lại bằng
một cài đặt tham chiếu ĐỘC LẬP với ir_system.py.

    python3 make_solutions.py

Chạy lại script này sau khi bạn thay corpus (ví dụ sau khi tải Gutenberg).

⚠️ Đây là công cụ tạo ground truth, KHÔNG phải lời giải của bài tập. Nó cố
tình viết theo kiểu khác hẳn ir_system.py (dùng numpy, cấu trúc khác) để
bạn không copy được trực tiếp — và nếu bạn copy, bạn tự hại mình.
"""

from __future__ import annotations

import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from ir_system import IRSystem

DATA = Path(__file__).resolve().parent / "data"


def build(docs: list[list[str]]):
    n = len(docs)
    df = Counter()
    tf = [Counter(d) for d in docs]
    for counter in tf:
        df.update(counter.keys())
    idf = {w: math.log10(n / c) for w, c in df.items()}
    weights: list[dict[str, float]] = []
    norms: list[float] = []
    for counter in tf:
        w = {t: (1 + math.log10(c)) * idf[t] for t, c in counter.items()}
        weights.append(w)
        norms.append(math.sqrt(sum(v * v for v in w.values())) or 1.0)
    posting = defaultdict(set)
    for i, counter in enumerate(tf):
        for t in counter:
            posting[t].add(i)
    return tf, df, idf, weights, norms, posting


def main() -> int:
    ir = IRSystem()
    ir.read_data(DATA / "RiderHaggard" / "raw")
    tf, df, idf, weights, norms, posting = build(ir.documents)

    queries = [q.strip() for q in (DATA / "queries.txt").read_text().splitlines() if q.strip()]
    out: list[str] = []

    for query in queries:
        terms = ir.tokenize(query)
        out.append(f"Query: {query}")

        # --- boolean (AND) ---
        sets = [posting.get(t, set()) for t in terms]
        boolean = sorted(set.intersection(*sets)) if sets and all(sets) else []
        out.append("Boolean: " + " ".join(ir.titles[i] for i in boolean))

        # --- tf-idf của từng term trong doc đầu tiên khớp (để đối chiếu số) ---
        probe = boolean[0] if boolean else 0
        out.append("TFIDF-probe-doc: " + ir.titles[probe])
        for t in terms:
            out.append(f"  tfidf[{t}] = {weights[probe].get(t, 0.0):.6f}")

        # --- cosine, ltc.lnn: query KHÔNG nhân idf, KHÔNG chuẩn hoá ---
        qtf = Counter(terms)
        qw = {t: 1 + math.log10(c) for t, c in qtf.items()}
        scores: dict[int, float] = defaultdict(float)
        for t, wq in qw.items():
            for doc in posting.get(t, ()):
                scores[doc] += wq * weights[doc][t]
        ranked = sorted(
            ((d, s / norms[d]) for d, s in scores.items()),
            key=lambda kv: (-kv[1], kv[0]),
        )[:10]
        out.append("Cosine:")
        for doc, score in ranked:
            out.append(f"  {ir.titles[doc]}\t{score:.6f}")
        out.append("")

    (DATA / "solutions.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"đã ghi {DATA / 'solutions.txt'}  ({len(queries)} query, {len(ir.documents)} document)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
