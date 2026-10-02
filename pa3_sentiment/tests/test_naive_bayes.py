"""Unit test PA3. Chạy: pytest pa3_sentiment/tests -q"""

import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from naive_bayes import (  # noqa: E402
    NEG,
    POS,
    Example,
    NaiveBayes,
    TrainSplit,
    cross_validation_splits,
    fold_of,
)

DATA = Path(__file__).resolve().parents[1] / "data" / "imdb1"


def trained(filter_stop=False, stopwords=None):
    clf = NaiveBayes(filter_stop_words=filter_stop, stopwords=stopwords or set())
    split = TrainSplit(
        train=[
            Example("great great movie loved it".split(), POS),
            Example("wonderful great film".split(), POS),
            Example("awful boring movie hated it".split(), NEG),
            Example("terrible awful film".split(), NEG),
        ]
    )
    try:
        clf.train(split)
    except NotImplementedError:
        pytest.skip("addExample chưa cài")
    return clf


# --- hạ tầng: chạy được ngay ----------------------------------------------


def test_fold_index_from_filename():
    assert fold_of("cv017_29123.txt") == 7
    assert fold_of("cv000_29590.txt") == 0
    assert fold_of("random.txt") == -1


def test_cv_splits_are_disjoint_and_cover_everything():
    if not DATA.exists():
        pytest.skip("thiếu data")
    splits = cross_validation_splits(DATA)
    assert len(splits) == 10
    total = len(splits[0].train) + len(splits[0].test)
    seen_test = 0
    for s in splits:
        assert len(s.train) + len(s.test) == total, "train/test phải phủ hết data"
        assert s.test, "fold rỗng — kiểm tra lại cách chia"
        seen_test += len(s.test)
    assert seen_test == total, "mỗi document phải nằm trong đúng 1 test fold"


# --- model: skip cho tới khi cài ------------------------------------------


def test_counts_are_accumulated():
    clf = trained()
    assert clf.n_docs == 4
    assert clf.class_doc_counts[POS] == 2
    assert clf.word_counts[POS]["great"] == 3
    assert clf.total_words[POS] == 8
    assert "hated" in clf.vocabulary


def test_classify_obvious_cases():
    clf = trained()
    try:
        assert clf.classify("great wonderful loved".split()) == POS
        assert clf.classify("awful terrible hated".split()) == NEG
    except NotImplementedError:
        pytest.skip("classify chưa cài")


def test_unseen_words_do_not_crash():
    """Từ chưa từng thấy không được gây ZeroDivisionError hay log(0)."""
    clf = trained()
    try:
        result = clf.classify("zzzqqq wwwxxx".split())
    except NotImplementedError:
        pytest.skip("classify chưa cài")
    except (ValueError, ZeroDivisionError) as e:
        pytest.fail(f"OOV làm crash: {e} — kiểm tra lại Laplace smoothing")
    assert result in (POS, NEG)


def test_symmetric_document_is_not_always_same_class():
    """Sanity check: model không phải lúc nào cũng trả về một lớp cố định."""
    clf = trained()
    try:
        a = clf.classify("great wonderful great".split())
        b = clf.classify("awful terrible awful".split())
    except NotImplementedError:
        pytest.skip("classify chưa cài")
    assert a != b, "model luôn đoán cùng một lớp — nhiều khả năng quên log P(c) hoặc sai mẫu số"


def test_stopword_filtering_actually_removes_words():
    clf = trained(filter_stop=True, stopwords={"it", "movie"})
    assert clf.word_counts[POS]["it"] == 0
    assert clf.word_counts[POS]["great"] == 3
