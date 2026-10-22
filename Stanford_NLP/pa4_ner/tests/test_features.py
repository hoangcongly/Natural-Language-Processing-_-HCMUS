"""Unit test PA4. Chạy: pytest pa4_ner/tests -q

Các test này KIỂM TRA RÀNG BUỘC của đề bài, không kiểm tra độ chính xác —
độ chính xác đo bằng evaluate.py.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from conll import extract_entities, read_conll  # noqa: E402
from feature_factory import FeatureFactory  # noqa: E402
from maxent import MaxEntClassifier  # noqa: E402

SENT = ["Mr.", "Oliver", "Bennett", "visited", "Oakland", "."]


@pytest.fixture
def ff():
    return FeatureFactory()


# --- ràng buộc của đề -----------------------------------------------------


def test_feature_names_are_unique(ff):
    """Tên feature trùng nhau = mất thông tin, vì hệ thống dùng tên làm ID."""
    for i in range(len(SENT)):
        feats = ff.compute_features(SENT, "O", i)
        assert len(feats) == len(set(feats)), f"vị trí {i}: có feature trùng tên"


def test_features_are_strings(ff):
    feats = ff.compute_features(SENT, "O", 1)
    assert all(isinstance(f, str) for f in feats)


def test_previous_label_actually_changes_features(ff):
    """Nếu đổi previousLabel mà feature không đổi thì model mất tính sequence."""
    a = ff.compute_features(SENT, "O", 2)
    b = ff.compute_features(SENT, "PERSON", 2)
    assert a != b, "previousLabel không ảnh hưởng feature — MEMM sẽ vô dụng"


def test_no_out_of_range_access(ff):
    """Feature ngữ cảnh phải xử lý được biên câu."""
    for i in (0, len(SENT) - 1):
        ff.compute_features(SENT, "O", i)  # không được ném IndexError


def test_single_token_sentence(ff):
    ff.compute_features(["Oliver"], "O", 0)


# --- span extraction (hạ tầng) -------------------------------------------


def test_entity_spans_are_grouped():
    words = ["Mr.", "Oliver", "Bennett", "left", "."]
    labels = ["O", "PERSON", "PERSON", "O", "O"]
    assert extract_entities(words, labels) == {(1, 3, "PERSON")}


def test_two_adjacent_entities_merge_into_one_span():
    """Hạn chế đã biết của nhãn IO: hai tên liền nhau bị gộp thành một span.

    Đây là lý do NER thật dùng nhãn BIO. Đề PA4 chỉ dùng PERSON/O nên ta
    chấp nhận hạn chế này — nhưng phải BIẾT là mình đang chấp nhận nó.
    """
    labels = ["PERSON", "PERSON", "PERSON", "PERSON"]
    assert extract_entities(["A", "B", "C", "D"], labels) == {(0, 4, "PERSON")}


def test_entity_at_end_of_sentence():
    assert extract_entities(["met", "Oliver"], ["O", "PERSON"]) == {(1, 2, "PERSON")}


# --- MaxEnt (hạ tầng) -----------------------------------------------------


def test_maxent_learns_a_separable_problem():
    clf = MaxEntClassifier(["PERSON", "O"], epochs=30, lr=0.5)
    clf.train([(["cap"], "PERSON")] * 20 + [(["low"], "O")] * 20, verbose=False)
    assert clf.classify(["cap"]) == "PERSON"
    assert clf.classify(["low"]) == "O"


def test_probabilities_sum_to_one():
    clf = MaxEntClassifier(["PERSON", "O"])
    probs = clf.probabilities(["anything"])
    assert sum(probs.values()) == pytest.approx(1.0)
