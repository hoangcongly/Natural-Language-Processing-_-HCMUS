"""Minimum edit distance + backtrace.

Tuần 1, video [1-3]. Dùng lại ở PA2 (sinh candidate sửa lỗi chính tả) và
PA8 (khớp tên vợ giữa wives.txt và small-wiki.xml).
"""

from __future__ import annotations

from typing import Iterator, Sequence

# Chi phí mặc định: Levenshtein (mọi thao tác = 1).
# Đề J+M dùng bản "weighted" với substitution = 2 — đổi qua DEFAULT_SUB_COST.
DEFAULT_INS_COST = 1
DEFAULT_DEL_COST = 1
DEFAULT_SUB_COST = 1


def min_edit_distance(
    source: Sequence,
    target: Sequence,
    *,
    ins_cost: int = DEFAULT_INS_COST,
    del_cost: int = DEFAULT_DEL_COST,
    sub_cost: int = DEFAULT_SUB_COST,
) -> int:
    """Khoảng cách Levenshtein bằng quy hoạch động.

    >>> min_edit_distance("intention", "execution")
    5
    >>> min_edit_distance("intention", "execution", sub_cost=2)
    8
    """
    n, m = len(source), len(target)
    # Chỉ giữ 2 hàng — O(min(n,m)) bộ nhớ. Dùng full_matrix() nếu cần backtrace.
    prev = [j * ins_cost for j in range(m + 1)]
    for i in range(1, n + 1):
        cur = [i * del_cost] + [0] * m
        for j in range(1, m + 1):
            substitution = prev[j - 1] + (0 if source[i - 1] == target[j - 1] else sub_cost)
            cur[j] = min(prev[j] + del_cost, cur[j - 1] + ins_cost, substitution)
        prev = cur
    return prev[m]


def full_matrix(
    source: Sequence,
    target: Sequence,
    *,
    ins_cost: int = DEFAULT_INS_COST,
    del_cost: int = DEFAULT_DEL_COST,
    sub_cost: int = DEFAULT_SUB_COST,
) -> list[list[int]]:
    """Trả về toàn bộ ma trận DP — cần cho backtrace và để vẽ minh họa."""
    n, m = len(source), len(target)
    d = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        d[i][0] = i * del_cost
    for j in range(1, m + 1):
        d[0][j] = j * ins_cost
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            substitution = d[i - 1][j - 1] + (0 if source[i - 1] == target[j - 1] else sub_cost)
            d[i][j] = min(d[i - 1][j] + del_cost, d[i][j - 1] + ins_cost, substitution)
    return d


def backtrace(source: Sequence, target: Sequence, **costs) -> list[tuple[str, str, str]]:
    """Dãy thao tác biến source thành target.

    Trả về list các bộ (op, ký-tự-nguồn, ký-tự-đích) với op thuộc
    {'match', 'sub', 'ins', 'del'}.

    >>> [op for op, _, _ in backtrace("cat", "cart")]
    ['match', 'match', 'ins', 'match']
    """
    ins_cost = costs.get("ins_cost", DEFAULT_INS_COST)
    del_cost = costs.get("del_cost", DEFAULT_DEL_COST)
    sub_cost = costs.get("sub_cost", DEFAULT_SUB_COST)
    d = full_matrix(source, target, ins_cost=ins_cost, del_cost=del_cost, sub_cost=sub_cost)

    ops: list[tuple[str, str, str]] = []
    i, j = len(source), len(target)
    while i > 0 or j > 0:
        if i > 0 and j > 0:
            same = source[i - 1] == target[j - 1]
            if d[i][j] == d[i - 1][j - 1] + (0 if same else sub_cost):
                ops.append(("match" if same else "sub", source[i - 1], target[j - 1]))
                i, j = i - 1, j - 1
                continue
        if i > 0 and d[i][j] == d[i - 1][j] + del_cost:
            ops.append(("del", source[i - 1], ""))
            i -= 1
            continue
        ops.append(("ins", "", target[j - 1]))
        j -= 1
    return list(reversed(ops))


def damerau_levenshtein(source: str, target: str) -> int:
    """Levenshtein + phép hoán vị 2 ký tự liền kề (transposition).

    Đây là metric mà EditModel của PA2 dùng để sinh candidate.

    >>> damerau_levenshtein("acress", "across")
    1
    >>> damerau_levenshtein("teh", "the")
    1
    """
    n, m = len(source), len(target)
    d = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        d[i][0] = i
    for j in range(m + 1):
        d[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cost = 0 if source[i - 1] == target[j - 1] else 1
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + cost)
            if (
                i > 1
                and j > 1
                and source[i - 1] == target[j - 2]
                and source[i - 2] == target[j - 1]
            ):
                d[i][j] = min(d[i][j], d[i - 2][j - 2] + 1)
    return d[n][m]


ALPHABET = "abcdefghijklmnopqrstuvwxyz"


def edits1(word: str, alphabet: str = ALPHABET) -> Iterator[tuple[str, str, str]]:
    """Sinh MỌI chuỗi cách `word` đúng 1 phép Damerau-Levenshtein.

    Yield bộ (candidate, op, detail) trong đó op thuộc
    {'del', 'trans', 'sub', 'ins'} — phần `detail` cần cho việc tra bảng
    count_1edit.txt của PA2.
    """
    splits = [(word[:i], word[i:]) for i in range(len(word) + 1)]
    for left, right in splits:
        if right:                                        # xóa
            yield left + right[1:], "del", f"{(left[-1:] or '<')}{right[0]}|{left[-1:] or '<'}"
        if len(right) > 1:                               # hoán vị
            yield left + right[1] + right[0] + right[2:], "trans", f"{right[0]}{right[1]}|{right[1]}{right[0]}"
        for c in alphabet:
            if right and c != right[0]:                  # thay thế
                yield left + c + right[1:], "sub", f"{c}|{right[0]}"
            yield left + c + right, "ins", f"{(left[-1:] or '<')}{c}|{left[-1:] or '<'}"


if __name__ == "__main__":
    import doctest

    doctest.testmod(verbose=True)
