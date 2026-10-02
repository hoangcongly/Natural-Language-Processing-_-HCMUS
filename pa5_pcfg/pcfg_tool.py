#!/usr/bin/env python3
"""Bộ công cụ PCFG — thay thế `pcfg.jar` đã mất cùng Coursera 2012.

    python3 pcfg_tool.py parse [-t] dev.sen *.gr
    python3 pcfg_tool.py generate [-t] [-n 20] *.gr
    python3 pcfg_tool.py validate *.gr

⚠️⚠️  CẢNH BÁO QUAN TRỌNG CHO PA6  ⚠️⚠️

File này chứa một cài đặt CKY parser HOÀN CHỈNH. PA6 yêu cầu bạn TỰ VIẾT
CKY từ đầu. Nếu bạn đọc file này trước khi làm PA6, bạn tự tước đi bài học
giá trị nhất của khóa học.

    ĐỪNG MỞ FILE NÀY. Chỉ dùng nó qua dòng lệnh.

Nếu bạn muốn tuyệt đối an toàn: làm PA6 TRƯỚC PA5, rồi dùng chính parser
bạn viết để chấm grammar PA5. Xem README.md của PA5.

---

Định dạng grammar (.gr), một luật mỗi dòng:

    weight <TAB> parent <TAB> child1 <space> child2 ...

Dòng bắt đầu bằng `#` là chú thích. Trọng số là số dương bất kỳ — công cụ
tự chuẩn hoá sao cho các luật cùng một vế trái tạo thành phân phối hợp lệ.
"""

from __future__ import annotations

import argparse
import math
import random
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

NEG_INF = float("-inf")
START = "START"


# ==========================================================================
# Đọc và chuẩn hoá grammar
# ==========================================================================


class Grammar:
    def __init__(self, paths: list[str | Path]):
        self.rules: dict[str, list[tuple[tuple[str, ...], float]]] = defaultdict(list)
        self.n_rules = 0
        for path in paths:
            self._read(path)
        self.nonterminals = set(self.rules)
        self.terminals = {
            sym
            for productions in self.rules.values()
            for children, _ in productions
            for sym in children
            if sym not in self.rules
        }
        self._normalize()
        self._binarize()

    def _read(self, path: str | Path) -> None:
        for lineno, raw in enumerate(
            Path(path).read_text(encoding="utf-8", errors="ignore").splitlines(), 1
        ):
            line = raw.split("#")[0].rstrip()
            if not line.strip():
                continue
            parts = line.split("\t")
            if len(parts) < 2:
                parts = line.split(None, 2)
            if len(parts) < 2:
                raise SystemExit(f"{path}:{lineno}: luật sai định dạng: {raw!r}")
            weight_s, parent = parts[0].strip(), parts[1].strip()
            children = tuple(parts[2].split()) if len(parts) > 2 else ()
            try:
                weight = float(weight_s)
            except ValueError:
                raise SystemExit(f"{path}:{lineno}: trọng số không phải số: {weight_s!r}")
            if weight <= 0:
                raise SystemExit(f"{path}:{lineno}: trọng số phải > 0 (thấy {weight})")
            self.rules[parent].append((children, weight))
            self.n_rules += 1

    def _normalize(self) -> None:
        """Chuyển trọng số thành xác suất theo từng vế trái, rồi lấy log2."""
        self.logprob: dict[str, list[tuple[tuple[str, ...], float]]] = {}
        for parent, productions in self.rules.items():
            total = sum(w for _, w in productions)
            self.logprob[parent] = [
                (children, math.log2(w / total)) for children, w in productions
            ]

    # -- nhị phân hoá nội bộ (để CKY chạy được trên luật n-ary) ------------

    def _binarize(self) -> None:
        self.binary: dict[tuple[str, str], list[tuple[str, float]]] = defaultdict(list)
        self.unary: dict[str, list[tuple[str, float]]] = defaultdict(list)
        self.lexical: dict[str, list[tuple[str, float]]] = defaultdict(list)
        self.epsilon: set[str] = set()
        fresh = 0

        for parent, productions in self.logprob.items():
            for children, lp in productions:
                if len(children) == 0:
                    self.epsilon.add(parent)
                elif len(children) == 1:
                    child = children[0]
                    if child in self.rules:
                        self.unary[child].append((parent, lp))
                    else:
                        self.lexical[child].append((parent, lp))
                elif len(children) == 2:
                    self.binary[(children[0], children[1])].append((parent, lp))
                else:
                    # A -> B C D E  =>  A -> B @1 ; @1 -> C @2 ; @2 -> D E
                    left = children[0]
                    head = parent
                    weight = lp
                    for i in range(1, len(children) - 1):
                        fresh += 1
                        mid = f"@{fresh}"
                        self.binary[(left, mid)].append((head, weight))
                        left, head, weight = children[i], mid, 0.0
                    self.binary[(left, children[-1])].append((head, weight))

        # với mỗi terminal, các preterminal có thể sinh ra nó
        for child, parents in list(self.lexical.items()):
            self.lexical[child] = parents


# ==========================================================================
# CKY parser  —  ⚠️ ĐỪNG ĐỌC TRƯỚC KHI LÀM XONG PA6
# ==========================================================================


class _Chart:
    """Ô chart: symbol -> (log2 prob, backpointer)."""

    __slots__ = ("cells",)

    def __init__(self, n: int):
        self.cells: list[list[dict]] = [[dict() for _ in range(n + 1)] for _ in range(n + 1)]


def _apply_unary(cell: dict, grammar: Grammar, max_iter: int = 8) -> None:
    for _ in range(max_iter):
        changed = False
        for child, lp_child in list(cell.items()):
            child_lp = lp_child[0]
            for parent, lp_rule in grammar.unary.get(child, ()):
                score = child_lp + lp_rule
                if parent not in cell or score > cell[parent][0]:
                    cell[parent] = (score, ("unary", child))
                    changed = True
        if not changed:
            return


def parse_sentence(words: list[str], grammar: Grammar):
    """Trả về (log2 prob của cây tốt nhất, cây) hoặc (-inf, None)."""
    n = len(words)
    if n == 0:
        return (0.0 if grammar.epsilon else NEG_INF), None
    chart = _Chart(n)

    for i, word in enumerate(words):
        cell = chart.cells[i][i + 1]
        # Bản thân từ cũng là một ký hiệu trong chart. Điều này cho phép các
        # luật terminal NHIỀU TỪ hoạt động, ví dụ:
        #     1  Proper  Uther Pendragon
        #     1  PP      through the THROUGH-NN
        # Đề bài: "parser coi mọi ký hiệu không có luật viết lại là terminal".
        cell[word] = (0.0, ("term", word))
        for parent, lp in grammar.lexical.get(word, ()):
            if parent not in cell or lp > cell[parent][0]:
                cell[parent] = (lp, ("lex", word))
        _apply_unary(cell, grammar)

    for span in range(2, n + 1):
        for start in range(0, n - span + 1):
            end = start + span
            cell = chart.cells[start][end]
            for split in range(start + 1, end):
                left_cell = chart.cells[start][split]
                right_cell = chart.cells[split][end]
                if not left_cell or not right_cell:
                    continue
                for b, (lb, _) in left_cell.items():
                    for c, (lc, _) in right_cell.items():
                        for parent, lp_rule in grammar.binary.get((b, c), ()):
                            score = lb + lc + lp_rule
                            if parent not in cell or score > cell[parent][0]:
                                cell[parent] = (score, ("bin", split, b, c))
            _apply_unary(cell, grammar)

    root = chart.cells[0][n].get(START)
    if root is None:
        return NEG_INF, None
    return root[0], _build_tree(chart, 0, n, START)


def _build_tree(chart: _Chart, i: int, j: int, symbol: str):
    entry = chart.cells[i][j].get(symbol)
    if entry is None:
        return symbol
    _, bp = entry
    if bp[0] == "term":
        return bp[1]
    if bp[0] == "lex":
        return (symbol, [bp[1]])
    if bp[0] == "unary":
        return (symbol, [_build_tree(chart, i, j, bp[1])])
    _, split, b, c = bp
    kids = [_build_tree(chart, i, split, b), _build_tree(chart, split, j, c)]
    node = (symbol, kids)
    return _strip_fresh(node)


def _strip_fresh(node):
    """Gỡ các ký hiệu @N do nhị phân hoá nội bộ sinh ra, trả cây về dạng n-ary."""
    if isinstance(node, str):
        return node
    label, kids = node
    flat = []
    for kid in kids:
        kid = _strip_fresh(kid)
        if isinstance(kid, tuple) and kid[0].startswith("@"):
            flat.extend(kid[1])
        else:
            flat.append(kid)
    return (label, flat)


def render_tree(node) -> str:
    """In cây theo định dạng Penn Treebank: (S (NP ...) (VP ...))"""
    if isinstance(node, str):
        return node
    label, kids = node
    return "(" + label + " " + " ".join(render_tree(k) for k in kids) + ")"


# ==========================================================================
# Sinh câu ngẫu nhiên
# ==========================================================================


def generate(grammar: Grammar, rng: random.Random, symbol: str = START, depth: int = 0):
    if depth > 60:
        return ["..."], "..."
    productions = grammar.logprob.get(symbol)
    if productions is None:
        return [symbol], symbol
    weights = [2 ** lp for _, lp in productions]
    children, _ = rng.choices(productions, weights=weights, k=1)[0]
    words, parts = [], []
    for child in children:
        w, t = generate(grammar, rng, child, depth + 1)
        words.extend(w)
        parts.append(t)
    return words, "(" + symbol + " " + " ".join(parts) + ")"


# ==========================================================================
# Các lệnh
# ==========================================================================


def cmd_parse(args) -> int:
    grammar = Grammar(args.grammars)
    sentences = [
        line.split()
        for line in Path(args.sentences).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    total_logprob, total_tokens, failed = 0.0, 0, 0

    for words in sentences:
        lp, tree = parse_sentence(words, grammar)
        total_tokens += len(words)
        if lp == NEG_INF:
            failed += 1
            print(f"-inf\t{' '.join(words)}")
            print("      ⚠️  KHÔNG PARSE ĐƯỢC — perplexity sẽ là vô cực.")
            print("          S2 của bạn phải sinh được MỌI chuỗi từ.")
            total_logprob = NEG_INF
            continue
        if total_logprob != NEG_INF:
            total_logprob += lp
        print(f"{lp:.4f}\t{' '.join(words)}")
        if args.trees and tree:
            print("        " + render_tree(tree))

    print("\n" + "=" * 60)
    if total_logprob == NEG_INF:
        print(f"❌ perplexity = ∞  ({failed}/{len(sentences)} câu không parse được)")
        print("   Sửa S2 trước khi làm bất cứ việc gì khác.")
        return 1
    ppl = 2 ** (-total_logprob / total_tokens)
    print(f"số câu      : {len(sentences)}")
    print(f"số token    : {total_tokens}")
    print(f"tổng log2 p : {total_logprob:.4f}")
    print(f"PERPLEXITY  : {ppl:.4f}    (càng thấp càng tốt)")
    print("=" * 60)
    return 0


def cmd_generate(args) -> int:
    grammar = Grammar(args.grammars)
    rng = random.Random(args.seed)
    for _ in range(args.n):
        words, tree = generate(grammar, rng)
        if args.trees:
            print(tree)
        print(" ".join(words))
    return 0


def cmd_validate(args) -> int:
    grammar = Grammar(args.grammars)
    allowed_path = Path(args.allowed)
    if not allowed_path.exists():
        print(f"[cảnh báo] không tìm thấy {allowed_path}, bỏ qua kiểm tra vocabulary")
        allowed = set()
    else:
        allowed = {
            w
            for line in allowed_path.read_text(encoding="utf-8").splitlines()
            for w in line.split()
        }

    in_grammar = grammar.terminals
    missing = sorted(allowed - in_grammar)
    extra = sorted(in_grammar - allowed)

    for w in missing:
        print(f"< {w}")
    for w in extra:
        print(f"> {w}")

    # Non-terminal không bao giờ sinh ra terminal nào => phí xác suất
    dead = sorted(
        s for s in grammar.nonterminals
        if not grammar.rules[s]
    )
    for s in dead:
        print(f"! {s} (non-terminal không có luật nào)")

    print("\n" + "=" * 60)
    print(f"luật    : {grammar.n_rules}")
    print(f"ký hiệu : {len(grammar.nonterminals)} non-terminal, {len(in_grammar)} terminal")
    print("'<' = từ được phép nhưng grammar không sinh ra")
    print("'>' = từ grammar sinh ra nhưng KHÔNG được phép (đề CẤM thêm từ mới)")
    if extra:
        print("\n❌ Grammar chứa từ ngoài danh sách cho phép — đề bài cấm điều này.")
        return 1
    if missing:
        print(f"\n⚠️  {len(missing)} từ được phép nhưng grammar không sinh ra.")
        print("   Nếu chúng xuất hiện trong test set, bạn sẽ nhận perplexity vô cực.")
        return 1
    print("\n✅ Vocabulary khớp hoàn toàn.")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Bộ công cụ PCFG cho PA5")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("parse", help="parse câu và tính perplexity")
    p.add_argument("sentences")
    p.add_argument("grammars", nargs="+")
    p.add_argument("-t", "--trees", action="store_true", help="in cây phân tích")
    p.set_defaults(func=cmd_parse)

    g = sub.add_parser("generate", help="sinh câu ngẫu nhiên từ grammar")
    g.add_argument("grammars", nargs="+")
    g.add_argument("-n", type=int, default=20)
    g.add_argument("-t", "--trees", action="store_true")
    g.add_argument("--seed", type=int, default=None)
    g.set_defaults(func=cmd_generate)

    v = sub.add_parser("validate", help="đối chiếu terminal với danh sách từ cho phép")
    v.add_argument("grammars", nargs="+")
    v.add_argument("--allowed", default=str(Path(__file__).resolve().parent / "data" / "allowed_words.txt"))
    v.set_defaults(func=cmd_validate)

    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
