"""Đọc data định dạng cột (CoNLL) — hạ tầng, không cần sửa.

Mỗi dòng: `token<TAB>label`. Dòng trống ngăn cách các câu.

    Jenny   PERSON
    lives   O
    in      O
    Oakland O
    .       O

Nhãn dùng trong PA4: PERSON và O (đề chỉ yêu cầu nhận diện tên người).
"""

from __future__ import annotations

from pathlib import Path

LABELS = ["PERSON", "O"]


def read_conll(path: str | Path) -> list[tuple[list[str], list[str]]]:
    sentences: list[tuple[list[str], list[str]]] = []
    words: list[str] = []
    labels: list[str] = []
    for line in Path(path).read_text(encoding="utf-8", errors="ignore").splitlines():
        line = line.rstrip("\n")
        if not line.strip():
            if words:
                sentences.append((words, labels))
                words, labels = [], []
            continue
        parts = line.split("\t") if "\t" in line else line.split()
        if len(parts) < 2:
            continue
        words.append(parts[0])
        labels.append(parts[-1])
    if words:
        sentences.append((words, labels))
    return sentences


def extract_entities(words: list[str], labels: list[str]) -> set[tuple[int, int, str]]:
    """Gom nhãn token thành SPAN thực thể: (start, end_exclusive, type).

    Đánh giá NER phải tính trên span, không phải trên token — đúng như
    video [4-2]/2 (Evaluation of NER) giải thích. Đoán đúng "Jenny" nhưng
    trượt "Smith" trong "Jenny Smith" là MỘT lỗi span, không phải nửa điểm.
    """
    spans: set[tuple[int, int, str]] = set()
    start = None
    for i, label in enumerate(labels):
        if label != "O":
            if start is None:
                start = i
        else:
            if start is not None:
                spans.add((start, i, "PERSON"))
                start = None
    if start is not None:
        spans.add((start, len(labels), "PERSON"))
    return spans
