"""Edit model (likelihood P(x|w)) — ĐỀ BÀI CHO SẴN, bạn không cần sửa.

Trong mô hình noisy channel:

    ŵ = argmax_w  P(x|w) · P(w)
                  \\____/   \\__/
                edit model   language model  <- PHẦN CỦA BẠN

File này lo phần P(x|w). Nó đọc bảng đếm `count_1edit.txt` (thống kê
Wikipedia về các phép sửa thường gặp) và sinh mọi candidate cách từ đã cho
đúng 1 phép Damerau-Levenshtein.

Theo đề: P(x|x) = 0.9 — tức 90% khả năng từ người ta gõ là đúng.
"""

from __future__ import annotations

import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common.edit_distance import ALPHABET, edits1  # noqa: E402

P_NO_EDIT = 0.9          # P(x|x) — đề bài quy định
LAMBDA = 0.1             # add-lambda smoothing cho bảng đếm edit


class EditModel:
    def __init__(self, edit_counts_path: str | Path | None = None,
                 vocabulary: set[str] | None = None):
        self.vocabulary = vocabulary or set()
        self.edit_counts: dict[str, int] = defaultdict(int)
        self.total_edits = 0
        if edit_counts_path and Path(edit_counts_path).exists():
            self._load_counts(edit_counts_path)

    def _load_counts(self, path: str | Path) -> None:
        for line in Path(path).read_text(encoding="utf-8", errors="ignore").splitlines():
            line = line.strip()
            if not line or "\t" not in line:
                continue
            edit, count = line.rsplit("\t", 1)
            try:
                self.edit_counts[edit] += int(count)
                self.total_edits += int(count)
            except ValueError:
                continue

    def edit_probability(self, edit: str) -> float:
        """P của một phép sửa cụ thể, add-lambda smoothing."""
        n_types = max(len(self.edit_counts), 1)
        return (self.edit_counts.get(edit, 0) + LAMBDA) / (
            self.total_edits + LAMBDA * n_types
        )

    def candidate_edits(self, word: str) -> list[tuple[str, float]]:
        """Mọi candidate của `word` kèm P(x|w), gồm cả chính nó.

        Chỉ giữ candidate nằm trong vocabulary (nếu vocabulary khác rỗng) —
        không có ích gì khi đề xuất một chuỗi không phải từ.
        """
        seen: dict[str, float] = {word: P_NO_EDIT}
        mass = 1.0 - P_NO_EDIT

        raw: dict[str, float] = {}
        for candidate, _op, detail in edits1(word, ALPHABET):
            if candidate == word:
                continue
            if self.vocabulary and candidate not in self.vocabulary:
                continue
            raw[candidate] = max(raw.get(candidate, 0.0), self.edit_probability(detail))

        total = sum(raw.values())
        if total > 0:
            for candidate, p in raw.items():
                seen[candidate] = mass * p / total

        return sorted(seen.items(), key=lambda kv: -kv[1])
