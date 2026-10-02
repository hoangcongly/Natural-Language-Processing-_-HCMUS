"""Unit test cho thư viện dùng chung. Chạy: pytest tests -q"""

import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.corpus import k_fold_splits  # noqa: E402
from common.edit_distance import (  # noqa: E402
    backtrace,
    damerau_levenshtein,
    edits1,
    min_edit_distance,
)
from common.metrics import (  # noqa: E402
    BinaryConfusion,
    accuracy,
    perplexity,
    prf_from_sets,
)
from common.tokenize import (  # noqa: E402
    filter_stopwords,
    sentence_split,
    word_tokenize,
)


# --- metrics --------------------------------------------------------------


def test_prf_basic():
    r = prf_from_sets({1, 2, 3}, {2, 3, 4})
    assert (r.tp, r.fp, r.fn) == (2, 1, 1)
    assert r.precision == pytest.approx(2 / 3)
    assert r.f1 == pytest.approx(2 / 3)


def test_prf_empty_prediction():
    r = prf_from_sets([], {1, 2})
    assert r.precision == 0.0 and r.recall == 0.0 and r.f1 == 0.0


def test_prf_ignores_duplicates():
    assert prf_from_sets([1, 1, 2], {1, 2}).tp == 2


def test_accuracy():
    assert accuracy(["a", "b", "c"], ["a", "x", "c"]) == pytest.approx(2 / 3)
    with pytest.raises(ValueError):
        accuracy(["a"], ["a", "b"])


def test_perplexity_matches_hand_calculation():
    """2 câu, mỗi câu log2 p = -3 và -5, tổng 4 token:
    2^(8/4) = 2^2 = 4"""
    assert perplexity([-3.0, -5.0], 4) == pytest.approx(4.0)


def test_perplexity_is_infinite_on_zero_probability():
    """Đề PA5: 'bị phạt rất nặng với xác suất gần 0'."""
    assert perplexity([-3.0, float("-inf")], 4) == float("inf")


def test_binary_confusion():
    cm = BinaryConfusion()
    for pred, gold in [(True, True), (True, False), (False, False), (False, True)]:
        cm.add(pred, gold)
    assert (cm.tp, cm.fp, cm.tn, cm.fn) == (1, 1, 1, 1)
    assert cm.accuracy == pytest.approx(0.5)


# --- edit distance --------------------------------------------------------


def test_classic_intention_execution():
    """Ví dụ kinh điển của J+M (video [1-3])."""
    assert min_edit_distance("intention", "execution") == 5
    assert min_edit_distance("intention", "execution", sub_cost=2) == 8


def test_edit_distance_edge_cases():
    assert min_edit_distance("", "") == 0
    assert min_edit_distance("abc", "") == 3
    assert min_edit_distance("", "abc") == 3
    assert min_edit_distance("same", "same") == 0


def test_backtrace_length_matches_distance():
    ops = backtrace("intention", "execution")
    non_match = sum(1 for op, _, _ in ops if op != "match")
    assert non_match == 5


def test_damerau_handles_transposition():
    assert damerau_levenshtein("teh", "the") == 1
    assert min_edit_distance("teh", "the") == 2   # Levenshtein thường cần 2


def test_edits1_contains_known_corrections():
    cands = {c for c, _, _ in edits1("teh")}
    assert "the" in cands     # hoán vị
    assert "te" in cands      # xóa
    assert "tech" in cands    # chèn


# --- tokenize -------------------------------------------------------------


def test_word_tokenize_splits_clitics():
    assert word_tokenize("doesn't") == ["does", "n't"]
    assert word_tokenize("I'm here") == ["I", "'m", "here"]


def test_word_tokenize_keeps_numbers_together():
    assert "12.50" in word_tokenize("It costs $12.50 today")
    assert "1,234" in word_tokenize("about 1,234 people")


def test_sentence_split_respects_abbreviations():
    got = sentence_split("Dr. Smith went home. He was tired!")
    assert got == ["Dr. Smith went home.", "He was tired!"]


def test_sentence_split_handles_initials():
    got = sentence_split("J. R. R. Tolkien wrote it. It was long.")
    assert len(got) == 2


def test_filter_stopwords():
    assert filter_stopwords(["the", "cat"], {"the"}) == ["cat"]


# --- cross-validation -----------------------------------------------------


def test_k_fold_covers_every_item_exactly_once():
    items = list(range(20))
    seen = []
    for train, test in k_fold_splits(items, k=5):
        assert len(train) + len(test) == 20
        assert not set(train) & set(test), "train và test bị chồng lấn"
        seen.extend(test)
    assert sorted(seen) == items
