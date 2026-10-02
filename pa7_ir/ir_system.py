#!/usr/bin/env python3
"""PA7 — Information Retrieval.

    Đề gốc: Other/Assignment/Week 7/Assignment Details.htm
    Bài giảng: [7-1] Information Retrieval (5 bài), [7-2] Ranked IR
               (đặc biệt bài "Calculating TF-IDF Cosine Scores")
    Đọc: MR+S chương 1, 2.4, chương 6, một phần chương 8

Cải thiện một hệ thống IR "khá tệ": xây inverted index, boolean retrieval,
tf-idf, và cosine similarity.

BỐN PHẦN — làm ĐÚNG THỨ TỰ NÀY (chúng xây trên nhau):

    1. index()            xây inverted index
    2. boolean_retrieve() trả về doc chứa TẤT CẢ từ trong query
    3. compute_tfidf()    tính và lưu trọng số tf-idf
    4. rank_retrieve()    thay Jaccard bằng cosine similarity
"""

from __future__ import annotations

import math
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common.corpus import iter_files, read_text  # noqa: E402


class IRSystem:
    def __init__(self):
        self.titles: list[str] = []
        self.documents: list[list[str]] = []
        self.vocab: list[str] = []

        self.inv_index: dict[str, set[int]] = {}
        self.tfidf: dict[str, dict[int, float]] = {}

    # ======================================================================
    # PHẦN 1 — Inverted index
    # ======================================================================

    def index(self) -> None:
        """Xây inverted index: từ -> tập document ID chứa từ đó.

        Dữ liệu đã được đọc sẵn vào:
            self.titles     -> list[str]        tên document
            self.documents  -> list[list[str]]  mỗi doc là list token
            self.vocab      -> list[str]        mọi từ khác nhau

        Lưu kết quả vào self.inv_index.

        Vì sao dùng inverted index thay vì term-document matrix: với 60
        document và vocab ~30k từ, ma trận đặc có 1.8 triệu ô mà hầu hết
        bằng 0. Inverted index chỉ lưu những ô khác 0. Video [7-1]/3.
        """
        # TODO: PA7 #1
        raise NotImplementedError("PA7 #1: cài index()")

    def get_posting(self, word: str) -> list[int]:
        """Trả về posting list (danh sách doc ID) của một từ, ĐÃ SẮP XẾP.

        Đây là API vào inverted index của bạn. Đề bài: "bạn phải cài nó thì
        mới được chấm đầy đủ."
        """
        # TODO: PA7 #1
        raise NotImplementedError("PA7 #1: cài get_posting()")

    # ======================================================================
    # PHẦN 2 — Boolean retrieval
    # ======================================================================

    def boolean_retrieve(self, query: list[str]) -> list[int]:
        """Trả về doc ID chứa TẤT CẢ các từ trong query.

        Đề bài: "vâng, chúng ta chỉ hỗ trợ phép AND".

        Gợi ý: đây là phép GIAO các posting list. Cách hiệu quả là giao từ
        posting list NGẮN NHẤT trước — video [7-1]/4 (Query Processing).

        Trả về list đã sắp xếp. Query có từ không tồn tại -> trả về [].
        """
        # TODO: PA7 #2
        raise NotImplementedError("PA7 #2: cài boolean_retrieve()")

    # ======================================================================
    # PHẦN 3 — TF-IDF
    # ======================================================================

    def compute_tfidf(self) -> None:
        """Tính và lưu trọng số tf-idf cho mọi cặp (từ, document).

        Công thức trong đề bài:

            w(t,d) = (1 + log10 tf(t,d)) × log10(N / df(t))

        trong đó:
            tf(t,d) = số lần từ t xuất hiện trong document d
            df(t)   = số document chứa từ t
            N       = tổng số document

        ⚠️ Chỉ tính khi tf(t,d) > 0. Nếu tf = 0 thì log10(0) = -inf.
           Trọng số của cặp không xuất hiện là 0, không phải -inf.

        Lưu vào self.tfidf, dạng self.tfidf[word][doc_id] = weight.
        """
        # TODO: PA7 #3
        raise NotImplementedError("PA7 #3: cài compute_tfidf()")

    def get_tfidf(self, word: str, document: int) -> float:
        """Trọng số tf-idf của một cặp (từ, doc). Không có -> 0.0."""
        # TODO: PA7 #3
        raise NotImplementedError("PA7 #3: cài get_tfidf()")

    # ======================================================================
    # PHẦN 4 — Cosine similarity
    # ======================================================================

    def rank_retrieve(self, query: list[str]) -> list[tuple[int, float]]:
        """Xếp hạng document theo cosine similarity với query.

        Trả về list (doc_id, score) sắp xếp giảm dần theo score.

        SƠ ĐỒ TRỌNG SỐ: ltc.lnn  (đề bài nói rõ điều này)

            document (ltc):  l = 1 + log10(tf)
                             t = × idf
                             c = chuẩn hoá cosine (chia cho độ dài vector)

            query    (lnn):  l = 1 + log10(tf)
                             n = KHÔNG nhân idf      ⬅ CHÚ Ý
                             n = KHÔNG chuẩn hoá

        Đề nhấn mạnh: "khi tính w(t,q) thì KHÔNG bao gồm thành phần idf.
        Tức là w(t,q) = 1 + log10 tf(t,q)."

        Đây là chi tiết dễ bỏ sót nhất của cả bài. Nhiều người nhân idf vào
        query rồi tự hỏi vì sao kết quả lệch so với solutions.txt.

        Công thức:

            score(q,d) = Σ_t  w(t,q) × w(t,d) / ||d||

        Vì query không được chuẩn hoá (n), ||q|| không xuất hiện — nó là
        hằng số với mọi document nên không ảnh hưởng thứ tự.

        Gợi ý hiệu năng: chỉ duyệt các document có trong posting list của
        từ trong query, đừng duyệt cả 60 document cho mỗi từ.
        """
        # TODO: PA7 #4
        raise NotImplementedError("PA7 #4: cài rank_retrieve()")

    # ======================================================================
    # CHO SẴN — baseline Jaccard (thứ bạn sẽ thay thế)
    # ======================================================================

    def jaccard_retrieve(self, query: list[str]) -> list[tuple[int, float]]:
        """Xếp hạng bằng hệ số Jaccard — baseline hiện tại của hệ thống.

        Vì sao Jaccard tệ (video [7-2]/2):
            - không tính đến TẦN SUẤT: từ xuất hiện 1 lần hay 50 lần như nhau
            - không tính đến ĐỘ HIẾM: "the" và "zulu" quan trọng như nhau
            - phạt document dài một cách thô bạo
        """
        q = set(query)
        scores: list[tuple[int, float]] = []
        for doc_id, doc in enumerate(self.documents):
            d = set(doc)
            union = len(q | d)
            scores.append((doc_id, len(q & d) / union if union else 0.0))
        return sorted(scores, key=lambda kv: (-kv[1], kv[0]))

    # ======================================================================
    # Hạ tầng — không cần sửa
    # ======================================================================

    def read_data(self, data_dir: str | Path) -> None:
        """Đọc thư mục raw/ chứa các file .txt."""
        root = Path(data_dir)
        if not root.is_dir():
            raise SystemExit(f"[THIẾU DATA] {root}\nXem data/README.md.")
        vocab: set[str] = set()
        for path in iter_files(root, suffix=".txt"):
            tokens = self.tokenize(read_text(path))
            self.titles.append(path.stem)
            self.documents.append(tokens)
            vocab.update(tokens)
        self.vocab = sorted(vocab)

    @staticmethod
    def tokenize(text: str) -> list[str]:
        """Tokenizer đơn giản: hạ chữ thường, giữ chữ và số.

        Cố tình giữ đơn giản để kết quả của bạn khớp được với solutions.txt.
        """
        import re

        return re.findall(r"[a-z0-9]+", text.lower())

    def process_query(self, query: str) -> list[str]:
        return self.tokenize(query)
