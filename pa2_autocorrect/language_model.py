#!/usr/bin/env python3
"""PA2 — Language models cho noisy-channel spelling correction.

    Đề gốc: Other/Assignment/Week 2/Assignment Details.htm
    Bài giảng: [2-1] Language Modeling (8 video), [2-2] Spelling Correction
    Đọc: J+M chương 4 toàn bộ, mục 5.9; Norvig "How to Write a Spelling Corrector"

Bạn cài 4 model. Mỗi model chỉ cần 2 method:

    train(corpus)          -> đếm thống kê từ corpus
    score(words) -> float  -> LOG-xác suất của câu

NGƯỠNG ĐẠT (lấy từ đề bài, đo trên dev set):

    Laplace Unigram        0.11
    Laplace Bigram         0.13
    Stupid Backoff         0.18
    Custom                 >= 0.18   (phải >= Stupid Backoff)

Đề nói thẳng: "hiệu năng chúng tôi kỳ vọng không cao lắm" — edit model rất
đơn giản, training data ít, bài toán khó. Đừng hoảng khi thấy số thấp.

⚠️ QUY TẮC SỐNG CÒN: làm việc hoàn toàn trong LOG SPACE. Nhân hàng nghìn
xác suất nhỏ sẽ underflow về 0 và mọi câu đều có score -inf.
"""

from __future__ import annotations

import math
from abc import ABC, abstractmethod
from collections import defaultdict

from holbrook import SENTENCE_END, SENTENCE_START, HolbrookCorpus

NEG_INF = float("-inf")


class LanguageModel(ABC):
    """Lớp cơ sở. Mọi model kế thừa và cài 2 method trừu tượng."""

    name = "base"

    def __init__(self, corpus: HolbrookCorpus | None = None):
        if corpus is not None:
            self.train(corpus)

    @abstractmethod
    def train(self, corpus: HolbrookCorpus) -> None:
        """Đếm thống kê. Câu lấy qua corpus.get_sentences().

        Dùng sentence.get_correct_sentence() — đã tự bọc <s> và </s>.
        """

    @abstractmethod
    def score(self, words: list[str]) -> float:
        """LOG-xác suất (log tự nhiên) của câu `words`.

        `words` đã bao gồm <s> ở đầu và </s> ở cuối.
        """


# ==========================================================================
# ĐỀ BÀI CHO SẴN — đọc kỹ để hiểu khuôn mẫu
# ==========================================================================


class UniformLanguageModel(LanguageModel):
    """Mọi từ trong vocabulary có xác suất như nhau. Đây là baseline sàn."""

    name = "Uniform"

    def train(self, corpus: HolbrookCorpus) -> None:
        self.words: set[str] = set()
        for sentence in corpus.get_sentences():
            for datum in sentence:
                self.words.add(datum.word)
        self.vocab_size = max(len(self.words), 1)

    def score(self, words: list[str]) -> float:
        return -len(words) * math.log(self.vocab_size)


# ==========================================================================
# PHẦN CỦA BẠN — 4 model
# ==========================================================================


class LaplaceUnigramLanguageModel(LanguageModel):
    """Unigram + add-one smoothing.

        P(w) = (count(w) + 1) / (N + V)

    trong đó N = tổng số token, V = kích thước vocabulary.

    Đề bài nói rõ: "Coi item ngoài vocabulary như một từ xuất hiện 0 lần."
    Nghĩa là OOV vẫn có xác suất (1 + 0) / (N + V) chứ không phải 0.

    Ngưỡng: 0.11
    """

    name = "Laplace Unigram"

    def train(self, corpus: HolbrookCorpus) -> None:
        self.counts: dict[str, int] = defaultdict(int)
        self.total = 0
        # TODO: duyệt corpus, đếm mỗi từ.
        #   for sentence in corpus.get_sentences():
        #       for word in sentence.get_correct_sentence():
        #           ...
        raise NotImplementedError("PA2: cài LaplaceUnigramLanguageModel.train")

    def score(self, words: list[str]) -> float:
        # TODO: cộng log P(w) cho từng từ.
        #   Nhớ +1 ở tử số và +V ở mẫu số.
        raise NotImplementedError("PA2: cài LaplaceUnigramLanguageModel.score")


class LaplaceBigramLanguageModel(LanguageModel):
    """Bigram + add-one smoothing.

        P(w_i | w_{i-1}) = (count(w_{i-1}, w_i) + 1) / (count(w_{i-1}) + V)

    Ngưỡng: 0.13

    Bẫy: mẫu số dùng count của TỪ ĐỨNG TRƯỚC, không phải tổng số token.
    """

    name = "Laplace Bigram"

    def train(self, corpus: HolbrookCorpus) -> None:
        self.bigram_counts: dict[tuple[str, str], int] = defaultdict(int)
        self.unigram_counts: dict[str, int] = defaultdict(int)
        # TODO
        raise NotImplementedError("PA2: cài LaplaceBigramLanguageModel.train")

    def score(self, words: list[str]) -> float:
        # TODO: duyệt từ i = 1 đến hết, cộng log P(words[i] | words[i-1]).
        raise NotImplementedError("PA2: cài LaplaceBigramLanguageModel.score")


class StupidBackoffLanguageModel(LanguageModel):
    """Bigram KHÔNG smooth, backoff về unigram add-one.

    Theo đề: "dùng bigram không smooth kết hợp backoff về unigram add-one".

        nếu count(w_{i-1}, w_i) > 0:
            P = count(w_{i-1}, w_i) / count(w_{i-1})
        ngược lại:
            P = 0.4 * P_laplace_unigram(w_i)

    Hệ số 0.4 là giá trị Brants et al. (2007) đề xuất — video [2-1]/6 có nhắc.
    Lưu ý đây KHÔNG phải phân phối xác suất hợp lệ (tổng > 1), nên mới gọi là
    "stupid". Nhưng nó chạy tốt và rẻ.

    Ngưỡng: 0.18
    """

    name = "Stupid Backoff"
    ALPHA = 0.4

    def train(self, corpus: HolbrookCorpus) -> None:
        # TODO: đếm cả unigram lẫn bigram.
        raise NotImplementedError("PA2: cài StupidBackoffLanguageModel.train")

    def score(self, words: list[str]) -> float:
        # TODO
        raise NotImplementedError("PA2: cài StupidBackoffLanguageModel.score")


class CustomLanguageModel(LanguageModel):
    """Model tự chọn. Phải >= Stupid Backoff (0.18).

    Gợi ý của đề: interpolated Kneser-Ney, Good-Turing, linear interpolation,
    trigram, hoặc bất cứ gì bạn nghĩ ra.

    KHUYẾN NGHỊ: **Interpolated Kneser-Ney** — video [2-1]/8 giảng chi tiết,
    và nó là state-of-the-art của họ n-gram.

        P_KN(w_i | w_{i-1}) = max(c(w_{i-1},w_i) - d, 0) / c(w_{i-1})
                              + lambda(w_{i-1}) * P_cont(w_i)

        P_cont(w) = |{v : c(v,w) > 0}| / |{(v,w) : c(v,w) > 0}|

        lambda(w_{i-1}) = d / c(w_{i-1}) * |{w : c(w_{i-1},w) > 0}|

    với d (discount) thường lấy 0.75.

    Trực giác của P_cont: "Francisco" xuất hiện nhiều nhưng CHỈ sau "San".
    Unigram thường sẽ đánh giá "Francisco" quá cao. Continuation probability
    đếm số NGỮ CẢNH KHÁC NHAU mà từ xuất hiện, nên hạ "Francisco" xuống đúng
    mức. Đây là ý tưởng cốt lõi của Kneser-Ney.

    ⚠️ Đề cấm: không được train trên dữ liệu ngoài tập đã cho.
    """

    name = "Custom (Kneser-Ney)"
    DISCOUNT = 0.75

    def train(self, corpus: HolbrookCorpus) -> None:
        # TODO
        raise NotImplementedError("PA2: cài CustomLanguageModel.train")

    def score(self, words: list[str]) -> float:
        # TODO
        raise NotImplementedError("PA2: cài CustomLanguageModel.score")


# Thứ tự này được evaluate.py dùng để in bảng kết quả.
ALL_MODELS: list[tuple[type[LanguageModel], float]] = [
    (UniformLanguageModel, 0.00),
    (LaplaceUnigramLanguageModel, 0.11),
    (LaplaceBigramLanguageModel, 0.13),
    (StupidBackoffLanguageModel, 0.18),
    (CustomLanguageModel, 0.18),
]
