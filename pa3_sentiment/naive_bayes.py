#!/usr/bin/env python3
"""PA3 — Sentiment Analysis bằng Multinomial Naive Bayes.

    Đề gốc: Other/Assignment/Week 3/Assignment Details.htm
    Bài giảng: [3-1] Text Classification and Naive Bayes (9 video), [3-2] Sentiment
    Đọc: MR+S chương 13 (tr. 234-250); Pang, Lee & Vaithyanathan 2002

Phân loại review phim thành `pos` / `neg`.

Thuật toán: Multinomial Naive Bayes + Laplace smoothing, theo đúng pseudocode
MR+S trang 260. Feature là TỪ. Cộng log-prob của từng token, quyết định nhị phân.

NGƯỠNG: accuracy ~0.81 bằng 10-fold cross-validation trên polarity dataset v2.0.

    Nếu bạn ra ~0.50  -> bug nghiêm trọng (đoán bừa)
    Nếu bạn ra ~0.78  -> thiếu smoothing, hoặc chưa dùng log
    Nếu bạn ra ~0.81  -> đúng
    Nếu bạn ra >0.90  -> RÒ RỈ DATA: bạn đang test trên data đã train

THÍ NGHIỆM BẮT BUỘC của đề: chạy 2 lần, có và không lọc stop-word, rồi TRẢ LỜI
trong báo cáo: lọc stop-word có cải thiện accuracy không? Vì sao?
"""

from __future__ import annotations

import math
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common.corpus import iter_files, read_text  # noqa: E402
from common.tokenize import load_stopwords  # noqa: E402

POS, NEG = "pos", "neg"


@dataclass
class Example:
    """Một review: các token + nhãn thật."""

    words: list[str]
    klass: str = ""


@dataclass
class TrainSplit:
    train: list[Example] = field(default_factory=list)
    test: list[Example] = field(default_factory=list)


class NaiveBayes:
    def __init__(self, filter_stop_words: bool = False, stopwords: set[str] | None = None):
        self.FILTER_STOP_WORDS = filter_stop_words
        self.stopwords = stopwords or set()

        # ---- Thống kê bạn cần điền trong addExample() --------------------
        self.class_doc_counts: dict[str, int] = defaultdict(int)     # số doc mỗi lớp
        self.word_counts: dict[str, dict[str, int]] = {              # đếm từ theo lớp
            POS: defaultdict(int),
            NEG: defaultdict(int),
        }
        self.total_words: dict[str, int] = defaultdict(int)          # tổng token mỗi lớp
        self.vocabulary: set[str] = set()
        self.n_docs = 0

    # ----------------------------------------------------------------------
    # PHẦN CỦA BẠN — chỉ sửa 2 method này (đề bài yêu cầu đúng như vậy)
    # ----------------------------------------------------------------------

    def addExample(self, klass: str, words: list[str]) -> None:
        """Cập nhật thống kê từ MỘT document đã biết nhãn.

        Args:
            klass: 'pos' hoặc 'neg'
            words: list token của document

        Cần cập nhật:
            self.class_doc_counts[klass] += 1
            self.n_docs += 1
            với mỗi từ:  self.word_counts[klass][w] += 1
                         self.total_words[klass] += 1
                         self.vocabulary.add(w)

        Nhớ gọi self.filterStopWords(words) nếu self.FILTER_STOP_WORDS bật.
        """
        # TODO: PA3
        raise NotImplementedError("PA3: cài NaiveBayes.addExample")

    def classify(self, words: list[str]) -> str:
        """Trả về 'pos' hoặc 'neg' cho một document.

        Công thức (MR+S tr.260), làm trong LOG SPACE:

            score(c) = log P(c) + Σ_w log P(w|c)

            P(c)   = class_doc_counts[c] / n_docs
            P(w|c) = (word_counts[c][w] + 1) / (total_words[c] + |V|)
                                          ‾‾‾                    ‾‾‾
                                    Laplace smoothing

        Lưu ý: |V| là kích thước vocabulary TOÀN CỤC (cả 2 lớp), không phải
        vocab riêng từng lớp. Đây là lỗi hay gặp nhất của bài này.

        Từ ngoài vocabulary: theo MR+S thì BỎ QUA (không tính vào tổng),
        vì nó cộng cùng một hằng số vào cả 2 lớp nên không ảnh hưởng argmax.
        """
        # TODO: PA3
        raise NotImplementedError("PA3: cài NaiveBayes.classify")

    # ----------------------------------------------------------------------
    # Hạ tầng — không cần sửa
    # ----------------------------------------------------------------------

    def filterStopWords(self, words: list[str]) -> list[str]:
        return [w for w in words if w not in self.stopwords and w.strip()]

    def train(self, split: TrainSplit) -> None:
        for example in split.train:
            words = example.words
            if self.FILTER_STOP_WORDS:
                words = self.filterStopWords(words)
            self.addExample(example.klass, words)

    def test(self, split: TrainSplit) -> list[str]:
        guesses = []
        for example in split.test:
            words = example.words
            if self.FILTER_STOP_WORDS:
                words = self.filterStopWords(words)
            guesses.append(self.classify(words))
        return guesses


# --------------------------------------------------------------------------
# Đọc data + chia fold
# --------------------------------------------------------------------------


def read_examples(data_dir: str | Path) -> list[Example]:
    """Đọc thư mục imdb1/ với cấu trúc pos/ và neg/.

    Định dạng polarity dataset v2.0:
        imdb1/pos/cv000_29590.txt
        imdb1/neg/cv000_29416.txt
    Tiền tố `cvNNN` chính là chỉ số fold (NNN % 10) — đề nói data "đã kèm
    sẵn cách chia cross-validation".
    """
    examples: list[Example] = []
    root = Path(data_dir)
    for klass in (POS, NEG):
        sub = root / klass
        if not sub.is_dir():
            raise SystemExit(
                f"[THIẾU DATA] không thấy {sub}\nXem data/README.md để lấy polarity dataset v2.0."
            )
        for path in iter_files(sub):
            examples.append(Example(read_text(path).split(), klass))
    return examples


def fold_of(path_name: str) -> int:
    """Lấy chỉ số fold từ tên file kiểu 'cv017_...' -> 7."""
    if path_name.startswith("cv") and len(path_name) > 5 and path_name[2:5].isdigit():
        return int(path_name[2:5]) % 10
    return -1


def cross_validation_splits(data_dir: str | Path, k: int = 10) -> list[TrainSplit]:
    """Chia 10 fold theo đúng quy ước của dataset (tiền tố cvNNN).

    Nếu tên file không theo quy ước cvNNN thì rơi về chia luân phiên theo
    thứ tự đọc — đủ dùng cho data mẫu.
    """
    root = Path(data_dir)
    tagged: list[tuple[int, Example]] = []
    counter = 0
    for klass in (POS, NEG):
        for path in iter_files(root / klass):
            f = fold_of(path.name)
            if f < 0:
                f = counter % k
                counter += 1
            tagged.append((f, Example(read_text(path).split(), klass)))

    splits: list[TrainSplit] = []
    for fold in range(k):
        s = TrainSplit()
        for f, ex in tagged:
            (s.test if f == fold else s.train).append(ex)
        splits.append(s)
    return splits


def load_default_stopwords() -> set[str]:
    path = Path(__file__).resolve().parent / "data" / "english.stop"
    return load_stopwords(path) if path.exists() else set()
