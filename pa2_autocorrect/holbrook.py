"""Đọc corpus Holbrook — hạ tầng cho PA2, bạn KHÔNG cần sửa file này.

Format file .dat: mỗi dòng một câu, lỗi chính tả được đánh dấu bằng thẻ

    I <ERR targ=have> hav </ERR> a cat .

nghĩa là: từ viết sai là "hav", từ đúng là "have".

Câu không có thẻ <ERR> là câu sạch, dùng để train language model.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

SENTENCE_START = "<s>"
SENTENCE_END = "</s>"

_ERR_RE = re.compile(r"<ERR\s+targ\s*=\s*([^>]*?)\s*>(.*?)</ERR>", re.IGNORECASE | re.DOTALL)


@dataclass
class Datum:
    """Một token. `error` rỗng nghĩa là token này viết đúng."""

    word: str           # dạng ĐÚNG
    error: str = ""     # dạng SAI (rỗng nếu không sai)

    @property
    def has_error(self) -> bool:
        return bool(self.error)

    def get_word(self) -> str:
        return self.word

    def get_error(self) -> str:
        return self.error or self.word

    def __str__(self) -> str:
        return f"{self.word}({self.error})" if self.error else self.word


@dataclass
class Sentence:
    data: list[Datum] = field(default_factory=list)

    def __iter__(self):
        return iter(self.data)

    def __len__(self) -> int:
        return len(self.data)

    def __getitem__(self, i):
        return self.data[i]

    def get_correct_sentence(self) -> list[str]:
        """Câu ở dạng đúng, đã bọc <s> ... </s>."""
        return [SENTENCE_START] + [d.word for d in self.data] + [SENTENCE_END]

    def get_error_sentence(self) -> list[str]:
        """Câu ở dạng có lỗi, đã bọc <s> ... </s>."""
        return [SENTENCE_START] + [d.get_error() for d in self.data] + [SENTENCE_END]

    def is_empty(self) -> bool:
        return not self.data

    def has_error(self) -> bool:
        return any(d.has_error for d in self.data)

    def __str__(self) -> str:
        return " ".join(str(d) for d in self.data)


class HolbrookCorpus:
    """Corpus + sinh test case sửa lỗi chính tả."""

    def __init__(self, path: str | Path | None = None):
        self.corpus: list[Sentence] = []
        if path is not None:
            self.read_file(path)

    def read_file(self, path: str | Path) -> None:
        text = Path(path).read_text(encoding="utf-8", errors="ignore")
        for line in text.splitlines():
            line = line.strip()
            if not line:
                continue
            sentence = self._parse_line(line)
            if not sentence.is_empty():
                self.corpus.append(sentence)

    @staticmethod
    def _parse_line(line: str) -> Sentence:
        data: list[Datum] = []
        pos = 0
        for m in _ERR_RE.finditer(line):
            for tok in line[pos : m.start()].split():
                data.append(Datum(tok))
            correct = m.group(1).strip()
            wrong = m.group(2).strip()
            correct_toks = correct.split()
            # Đề chỉ xét lỗi 1 từ ↔ 1 từ; bỏ qua các trường hợp phức tạp hơn.
            if len(correct_toks) == 1 and len(wrong.split()) == 1:
                data.append(Datum(correct_toks[0], wrong))
            else:
                for tok in correct_toks:
                    data.append(Datum(tok))
            pos = m.end()
        for tok in line[pos:].split():
            data.append(Datum(tok))
        return Sentence(data)

    # -- API dùng trong train() của language model -------------------------

    def get_sentences(self) -> list[Sentence]:
        return self.corpus

    def __iter__(self):
        return iter(self.corpus)

    def __len__(self) -> int:
        return len(self.corpus)

    def slice_corpus(self, predicate) -> "HolbrookCorpus":
        out = HolbrookCorpus()
        out.corpus = [s for s in self.corpus if predicate(s)]
        return out

    def generate_test_cases(self) -> list[Sentence]:
        """Chỉ giữ các câu có ĐÚNG MỘT lỗi — đúng giả định của đề bài."""
        return [s for s in self.corpus if sum(d.has_error for d in s) == 1]

    def vocabulary(self) -> set[str]:
        vocab = {SENTENCE_START, SENTENCE_END}
        for sentence in self.corpus:
            vocab.update(d.word for d in sentence)
        return vocab
