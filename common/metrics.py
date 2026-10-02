"""Các độ đo đánh giá dùng chung cho cả 8 đồ án.

Nguyên tắc: MỌI đồ án đều phải đo được bằng một hàm ở đây trước khi bạn
viết dòng thuật toán đầu tiên. Xem README.md mục "Quy trình làm một PA".
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Iterable, Sequence, Hashable


# --------------------------------------------------------------------------
# Precision / Recall / F1  (PA1, PA4, PA6)
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class PRF:
    """Kết quả precision / recall / F1 kèm số đếm thô để debug."""

    tp: int
    fp: int
    fn: int

    @property
    def precision(self) -> float:
        denom = self.tp + self.fp
        return self.tp / denom if denom else 0.0

    @property
    def recall(self) -> float:
        denom = self.tp + self.fn
        return self.tp / denom if denom else 0.0

    @property
    def f1(self) -> float:
        p, r = self.precision, self.recall
        return 2 * p * r / (p + r) if (p + r) else 0.0

    def __str__(self) -> str:
        return (
            f"P={self.precision:6.2%}  R={self.recall:6.2%}  F1={self.f1:6.2%}"
            f"   (tp={self.tp} fp={self.fp} fn={self.fn})"
        )


def prf_from_sets(predicted: Iterable[Hashable], gold: Iterable[Hashable]) -> PRF:
    """P/R/F1 khi bài toán là 'trích ra một TẬP các item' (PA1, PA4, PA6).

    Trùng lặp bị bỏ qua — dùng set semantics, giống autograder gốc của PA1.
    """
    pred_set, gold_set = set(predicted), set(gold)
    return PRF(
        tp=len(pred_set & gold_set),
        fp=len(pred_set - gold_set),
        fn=len(gold_set - pred_set),
    )


def prf_from_counts(tp: int, fp: int, fn: int) -> PRF:
    return PRF(tp=tp, fp=fp, fn=fn)


def print_prf_report(
    predicted: Iterable[Hashable],
    gold: Iterable[Hashable],
    *,
    limit: int = 20,
    label: str = "",
) -> PRF:
    """In báo cáo TP / FP / FN theo đúng format của autograder Stanford gốc.

    `limit` giới hạn số dòng in ra mỗi mục để output còn đọc được; đặt
    limit=0 để in tất cả.
    """
    pred_set, gold_set = set(predicted), set(gold)
    tp = sorted(pred_set & gold_set, key=str)
    fp = sorted(pred_set - gold_set, key=str)
    fn = sorted(gold_set - pred_set, key=str)

    def _dump(title: str, items: list) -> None:
        print(f"\n{title} ({len(items)}) " + "#" * 40)
        shown = items if limit == 0 else items[:limit]
        for item in shown:
            print("  " + (" ".join(map(str, item)) if isinstance(item, tuple) else str(item)))
        if len(items) > len(shown):
            print(f"  ... còn {len(items) - len(shown)} dòng nữa (dùng limit=0 để xem hết)")

    if label:
        print(f"\n===== {label} =====")
    _dump("True Positives", tp)
    _dump("False Positives", fp)
    _dump("False Negatives", fn)

    result = PRF(tp=len(tp), fp=len(fp), fn=len(fn))
    print(f"\n{result}\n")
    return result


# --------------------------------------------------------------------------
# Accuracy  (PA2, PA3)
# --------------------------------------------------------------------------


def accuracy(predicted: Sequence, gold: Sequence) -> float:
    if len(predicted) != len(gold):
        raise ValueError(f"độ dài lệch nhau: {len(predicted)} vs {len(gold)}")
    if not gold:
        return 0.0
    return sum(p == g for p, g in zip(predicted, gold)) / len(gold)


@dataclass
class BinaryConfusion:
    """Ma trận nhầm lẫn 2 lớp — dùng cho PA3 (pos/neg)."""

    tp: int = 0
    fp: int = 0
    tn: int = 0
    fn: int = 0

    def add(self, predicted: bool, gold: bool) -> None:
        if predicted and gold:
            self.tp += 1
        elif predicted and not gold:
            self.fp += 1
        elif not predicted and gold:
            self.fn += 1
        else:
            self.tn += 1

    @property
    def accuracy(self) -> float:
        total = self.tp + self.fp + self.tn + self.fn
        return (self.tp + self.tn) / total if total else 0.0

    def __str__(self) -> str:
        return (
            f"acc={self.accuracy:6.2%}  "
            f"[tp={self.tp} fp={self.fp} tn={self.tn} fn={self.fn}]"
        )


# --------------------------------------------------------------------------
# Perplexity / cross-entropy  (PA2, PA5)
# --------------------------------------------------------------------------


def perplexity(log2_probs: Iterable[float], n_tokens: int) -> float:
    """Perplexity từ các log2-xác suất CÂU và tổng số token.

    Công thức trong đề PA5:
        2 ^ ( -(sum log2 p(s_i)) / (sum |s_i|) )

    Một câu có xác suất 0 (log2 = -inf) ⇒ perplexity = inf. Đề nói rõ:
    "Bạn sẽ bị phạt rất nặng với xác suất gần 0."
    """
    if n_tokens <= 0:
        raise ValueError("n_tokens phải > 0")
    total = 0.0
    for lp in log2_probs:
        if lp == float("-inf") or math.isnan(lp):
            return float("inf")
        total += lp
    return 2.0 ** (-total / n_tokens)


def perplexity_from_ln(ln_probs: Iterable[float], n_tokens: int) -> float:
    """Như trên nhưng nhận log tự nhiên (math.log) thay vì log2."""
    return perplexity((lp / math.log(2) for lp in ln_probs), n_tokens)


def cross_entropy(log2_probs: Iterable[float], n_tokens: int) -> float:
    return math.log2(perplexity(log2_probs, n_tokens))


# --------------------------------------------------------------------------
# Tiện ích số học an toàn cho log-space
# --------------------------------------------------------------------------

NEG_INF = float("-inf")


def log2_safe(x: float) -> float:
    """log2(x) nhưng log2(0) = -inf thay vì ném ValueError."""
    return math.log2(x) if x > 0 else NEG_INF


def logsumexp2(values: Sequence[float]) -> float:
    """log2(sum(2^v)) ổn định số học — dùng khi cộng xác suất trong log space."""
    finite = [v for v in values if v != NEG_INF]
    if not finite:
        return NEG_INF
    m = max(finite)
    return m + math.log2(sum(2.0 ** (v - m) for v in finite))
