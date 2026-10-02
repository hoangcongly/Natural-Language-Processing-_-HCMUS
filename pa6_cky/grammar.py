"""Grammar, Lexicon, UnaryRule, BinaryRule — HẠ TẦNG, không cần sửa.

Tương ứng `Grammar`, `Lexicon`, `UnaryRule`, `BinaryRule` trong bản Java gốc.

Học PCFG từ treebank bằng MLE thuần (đề bài nói rõ: KHÔNG smooth luật):

    P̂(Nʲ → ζ) = C(Nʲ → ζ) / Σ_γ C(Nʲ → γ)
"""

from __future__ import annotations

import math
from collections import defaultdict
from dataclasses import dataclass

from trees import Tree


@dataclass(frozen=True)
class UnaryRule:
    parent: str
    child: str
    score: float = 0.0   # log-prob

    def __str__(self) -> str:
        return f"{self.parent} -> {self.child} [{self.score:.4f}]"


@dataclass(frozen=True)
class BinaryRule:
    parent: str
    left_child: str
    right_child: str
    score: float = 0.0   # log-prob

    def __str__(self) -> str:
        return f"{self.parent} -> {self.left_child} {self.right_child} [{self.score:.4f}]"


class Grammar:
    """PCFG học từ tập cây ĐÃ NHỊ PHÂN HOÁ."""

    def __init__(self, trees: list[Tree]):
        unary_counts: dict[tuple[str, str], int] = defaultdict(int)
        binary_counts: dict[tuple[str, str, str], int] = defaultdict(int)
        symbol_counts: dict[str, int] = defaultdict(int)

        for tree in trees:
            self._tally(tree, unary_counts, binary_counts, symbol_counts)

        self.unary_by_child: dict[str, list[UnaryRule]] = defaultdict(list)
        self.unary_by_parent: dict[str, list[UnaryRule]] = defaultdict(list)
        for (parent, child), count in unary_counts.items():
            rule = UnaryRule(parent, child, math.log(count / symbol_counts[parent]))
            self.unary_by_child[child].append(rule)
            self.unary_by_parent[parent].append(rule)

        self.binary_by_left: dict[str, list[BinaryRule]] = defaultdict(list)
        self.binary_by_right: dict[str, list[BinaryRule]] = defaultdict(list)
        for (parent, left, right), count in binary_counts.items():
            rule = BinaryRule(parent, left, right, math.log(count / symbol_counts[parent]))
            self.binary_by_left[left].append(rule)
            self.binary_by_right[right].append(rule)

        self.states = set(symbol_counts)

    @staticmethod
    def _tally(tree: Tree, unary, binary, symbols) -> None:
        if tree.is_leaf() or tree.is_preterminal():
            return
        symbols[tree.label] += 1
        n = len(tree.children)
        if n == 1:
            unary[(tree.label, tree.children[0].label)] += 1
        elif n == 2:
            binary[(tree.label, tree.children[0].label, tree.children[1].label)] += 1
        else:
            raise ValueError(
                f"cây chưa được nhị phân hoá: {tree.label} có {n} con. "
                "Gọi TreeAnnotations.annotate_tree() trước khi dựng Grammar."
            )
        for child in tree.children:
            Grammar._tally(child, unary, binary, symbols)

    def get_unary_rules_by_child(self, child: str) -> list[UnaryRule]:
        return self.unary_by_child.get(child, [])

    def get_binary_rules_by_left_child(self, left: str) -> list[BinaryRule]:
        return self.binary_by_left.get(left, [])

    def get_binary_rules_by_right_child(self, right: str) -> list[BinaryRule]:
        return self.binary_by_right.get(right, [])

    def __str__(self) -> str:
        n_unary = sum(len(v) for v in self.unary_by_parent.values())
        n_binary = sum(len(v) for v in self.binary_by_left.values())
        return f"Grammar({len(self.states)} ký hiệu, {n_unary} unary, {n_binary} binary)"


class Lexicon:
    """Xác suất preterminal P(tag -> word), có xử lý từ hiếm/từ lạ.

    Đề bài: 'Lexicon tuy tối giản nhưng xử lý từ hiếm và từ lạ đủ tốt cho
    mục đích của bài này.'
    """

    UNKNOWN_THRESHOLD = 1   # từ xuất hiện <= ngưỡng này được coi là hiếm

    def __init__(self, trees: list[Tree]):
        self.word_to_tag_counts: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
        self.tag_counts: dict[str, int] = defaultdict(int)
        self.word_counts: dict[str, int] = defaultdict(int)
        self.total = 0

        for tree in trees:
            words = tree.get_yield()
            tags = tree.get_preterminal_yield()
            for word, tag in zip(words, tags):
                self.word_to_tag_counts[word][tag] += 1
                self.tag_counts[tag] += 1
                self.word_counts[word] += 1
                self.total += 1

        # Phân phối cho từ lạ: ước lượng từ các từ chỉ xuất hiện 1 lần
        self.unknown_tag_counts: dict[str, int] = defaultdict(int)
        for word, count in self.word_counts.items():
            if count <= self.UNKNOWN_THRESHOLD:
                for tag, c in self.word_to_tag_counts[word].items():
                    self.unknown_tag_counts[tag] += c
        self.unknown_total = max(sum(self.unknown_tag_counts.values()), 1)

    def get_all_tags(self) -> set[str]:
        return set(self.tag_counts)

    def score_tagging(self, word: str, tag: str) -> float:
        """log P(word | tag), có nội suy với phân phối từ lạ."""
        count = self.word_to_tag_counts.get(word, {}).get(tag, 0)
        word_total = self.word_counts.get(word, 0)
        tag_total = self.tag_counts.get(tag, 0)
        if tag_total == 0:
            return float("-inf")

        p_unknown = self.unknown_tag_counts.get(tag, 0) / self.unknown_total
        if word_total == 0:                         # từ hoàn toàn lạ
            p = p_unknown * 1e-2
        else:
            smoothing = 1.0 if word_total <= self.UNKNOWN_THRESHOLD else 0.0
            p = (count + smoothing * p_unknown) / (tag_total + smoothing)
        return math.log(p) if p > 0 else float("-inf")

    def get_tag_scores(self, word: str) -> dict[str, float]:
        """Mọi tag khả dĩ cho một từ, kèm log-prob. Dùng để khởi tạo chart."""
        out: dict[str, float] = {}
        for tag in self.tag_counts:
            score = self.score_tagging(word, tag)
            if score != float("-inf"):
                out[tag] = score
        return out
