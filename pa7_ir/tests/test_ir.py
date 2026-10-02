"""Unit test PA7. Chạy: pytest pa7_ir/tests -q"""

import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from ir_system import IRSystem  # noqa: E402


@pytest.fixture
def ir():
    """Corpus tí hon, tính tay được — để bạn kiểm chứng công thức."""
    s = IRSystem()
    s.titles = ["d0", "d1", "d2"]
    s.documents = [
        ["cat", "cat", "dog"],      # tf(cat)=2, tf(dog)=1
        ["dog", "bird"],
        ["cat", "bird", "bird"],
    ]
    s.vocab = sorted({w for d in s.documents for w in d})
    try:
        s.index()
    except NotImplementedError:
        pytest.skip("index() chưa cài")
    return s


def with_tfidf(ir):
    try:
        ir.compute_tfidf()
    except NotImplementedError:
        pytest.skip("compute_tfidf() chưa cài")
    return ir


# --- #1 inverted index ----------------------------------------------------


def test_posting_lists(ir):
    assert ir.get_posting("cat") == [0, 2]
    assert ir.get_posting("dog") == [0, 1]
    assert ir.get_posting("bird") == [1, 2]


def test_posting_of_unknown_word_is_empty(ir):
    assert ir.get_posting("zebra") == []


def test_posting_has_no_duplicates(ir):
    """'cat' xuất hiện 2 lần trong d0 nhưng posting chỉ được chứa 0 một lần."""
    assert ir.get_posting("cat").count(0) == 1


# --- #2 boolean retrieval -------------------------------------------------


def test_boolean_is_conjunction(ir):
    try:
        assert ir.boolean_retrieve(["cat", "dog"]) == [0]
        assert ir.boolean_retrieve(["bird"]) == [1, 2]
    except NotImplementedError:
        pytest.skip("boolean_retrieve() chưa cài")


def test_boolean_with_missing_word_returns_nothing(ir):
    try:
        assert ir.boolean_retrieve(["cat", "zebra"]) == []
    except NotImplementedError:
        pytest.skip("boolean_retrieve() chưa cài")


# --- #3 tf-idf ------------------------------------------------------------


def test_tfidf_formula(ir):
    """w(t,d) = (1 + log10 tf) × log10(N/df), tính tay:

    cat trong d0: tf=2, df=2, N=3
        (1 + log10 2) × log10(3/2) = 1.30103 × 0.176091 = 0.229147
    """
    with_tfidf(ir)
    expected = (1 + math.log10(2)) * math.log10(3 / 2)
    assert ir.get_tfidf("cat", 0) == pytest.approx(expected, abs=1e-9)


def test_tfidf_is_zero_for_absent_word(ir):
    """Không có mặt -> 0.0, KHÔNG phải -inf (log10(0) sẽ nổ)."""
    with_tfidf(ir)
    assert ir.get_tfidf("cat", 1) == 0.0
    assert ir.get_tfidf("zebra", 0) == 0.0


def test_term_in_every_document_has_zero_weight(ir):
    """df = N  =>  log10(N/df) = log10(1) = 0. Từ phổ biến vô dụng."""
    s = IRSystem()
    s.titles = ["a", "b"]
    s.documents = [["the", "cat"], ["the", "dog"]]
    s.vocab = ["cat", "dog", "the"]
    s.index()
    with_tfidf(s)
    assert s.get_tfidf("the", 0) == pytest.approx(0.0, abs=1e-12)


# --- #4 cosine ------------------------------------------------------------


def test_ranking_is_sorted_descending(ir):
    with_tfidf(ir)
    try:
        ranked = ir.rank_retrieve(["cat"])
    except NotImplementedError:
        pytest.skip("rank_retrieve() chưa cài")
    scores = [s for _, s in ranked]
    assert scores == sorted(scores, reverse=True)


def test_query_weight_excludes_idf(ir):
    """Kiểm tra CHI TIẾT DỄ SAI NHẤT của cả bài.

    Sơ đồ ltc.lnn: trọng số query KHÔNG nhân idf.
    Nếu bạn nhân idf vào query, mọi score sẽ bị bình phương hệ số idf và
    lệch khỏi solutions.txt — dù thứ tự có thể vẫn đúng.
    """
    with_tfidf(ir)
    try:
        ranked = dict(ir.rank_retrieve(["cat"]))
    except NotImplementedError:
        pytest.skip("rank_retrieve() chưa cài")

    # tính tay cho d0
    w_cat_d0 = (1 + math.log10(2)) * math.log10(3 / 2)
    w_dog_d0 = (1 + math.log10(1)) * math.log10(3 / 2)
    norm_d0 = math.sqrt(w_cat_d0 ** 2 + w_dog_d0 ** 2)
    expected = (1 + math.log10(1)) * w_cat_d0 / norm_d0   # w(t,q) = 1, KHÔNG có idf

    assert ranked[0] == pytest.approx(expected, abs=1e-9), (
        "score lệch — nhiều khả năng bạn đã nhân idf vào trọng số query"
    )


def test_document_without_query_terms_is_absent_or_zero(ir):
    with_tfidf(ir)
    try:
        ranked = dict(ir.rank_retrieve(["cat"]))
    except NotImplementedError:
        pytest.skip("rank_retrieve() chưa cài")
    assert ranked.get(1, 0.0) == pytest.approx(0.0)


# --- tokenizer ------------------------------------------------------------


def test_tokenizer_lowercases_and_strips_punctuation():
    assert IRSystem.tokenize("The Zulu King's spear!") == ["the", "zulu", "king", "s", "spear"]
