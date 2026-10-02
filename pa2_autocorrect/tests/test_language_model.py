"""Unit test PA2 — kiểm tra TÍNH CHẤT TOÁN HỌC của language model.

Chạy: pytest pa2_autocorrect/tests -q

Các test này bắt đúng những bug hay gặp nhất: quên log space, phân phối
không tổng về 1, OOV trả về -inf.
"""

import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from holbrook import SENTENCE_END, SENTENCE_START, HolbrookCorpus  # noqa: E402
from language_model import (  # noqa: E402
    CustomLanguageModel,
    LaplaceBigramLanguageModel,
    LaplaceUnigramLanguageModel,
    StupidBackoffLanguageModel,
)

DATA = Path(__file__).resolve().parents[1] / "data"
IMPLEMENTED = [
    LaplaceUnigramLanguageModel,
    LaplaceBigramLanguageModel,
    StupidBackoffLanguageModel,
    CustomLanguageModel,
]


@pytest.fixture(scope="module")
def corpus():
    return HolbrookCorpus(DATA / "holbrook-tagged-train.dat")


def build(cls, corpus):
    try:
        return cls(corpus)
    except NotImplementedError:
        pytest.skip(f"{cls.name} chưa cài")


# --- test parser corpus (đã chạy được ngay) -------------------------------


def test_err_tag_parsing():
    c = HolbrookCorpus()
    c.corpus = [c._parse_line("I <ERR targ=have> hav </ERR> a cat .")]
    s = c.corpus[0]
    assert s.get_correct_sentence() == [SENTENCE_START, "I", "have", "a", "cat", ".", SENTENCE_END]
    assert s.get_error_sentence() == [SENTENCE_START, "I", "hav", "a", "cat", ".", SENTENCE_END]


def test_only_single_error_sentences_are_test_cases():
    c = HolbrookCorpus()
    c.corpus = [
        c._parse_line("I <ERR targ=have> hav </ERR> a cat ."),
        c._parse_line("I <ERR targ=have> hav </ERR> a <ERR targ=cat> kat </ERR> ."),
        c._parse_line("No errors here ."),
    ]
    assert len(c.generate_test_cases()) == 1


# --- test tính chất model (skip cho tới khi bạn cài) ----------------------


@pytest.mark.parametrize("cls", IMPLEMENTED)
def test_score_is_in_log_space(cls, corpus):
    """Score phải ÂM. Nếu bạn thấy số trong [0,1] là bạn quên lấy log."""
    lm = build(cls, corpus)
    score = lm.score([SENTENCE_START, "I", "have", "a", "cat", ".", SENTENCE_END])
    assert score < 0, f"{cls.name}: score={score} — có vẻ bạn chưa dùng log"
    assert score > -1e6, f"{cls.name}: score quá nhỏ, khả năng underflow"


@pytest.mark.parametrize("cls", IMPLEMENTED)
def test_oov_does_not_give_negative_infinity(cls, corpus):
    """Từ lạ phải có xác suất > 0 nhờ smoothing, không được là -inf."""
    lm = build(cls, corpus)
    score = lm.score([SENTENCE_START, "zzzqqq", "wwwxxx", SENTENCE_END])
    assert score != float("-inf"), f"{cls.name}: OOV cho -inf — smoothing sai"
    assert not math.isnan(score)


@pytest.mark.parametrize("cls", IMPLEMENTED)
def test_seen_sentence_beats_gibberish(cls, corpus):
    """Câu có trong training phải có score cao hơn chuỗi từ vô nghĩa."""
    lm = build(cls, corpus)
    good = lm.score([SENTENCE_START, "I", "have", "a", "cat", SENTENCE_END])
    bad = lm.score([SENTENCE_START, "cat", "a", "have", "I", SENTENCE_END])
    assert good >= bad, f"{cls.name}: không phân biệt được câu hợp lý"


def test_unigram_distribution_sums_to_one(corpus):
    """Với unigram add-one, tổng P(w) trên toàn vocabulary + 1 OOV phải = 1."""
    lm = build(LaplaceUnigramLanguageModel, corpus)
    vocab = set(lm.counts) if hasattr(lm, "counts") else set()
    if not vocab:
        pytest.skip("model không expose .counts")
    total = sum(math.exp(lm.score([w])) for w in vocab)
    assert total == pytest.approx(1.0, abs=0.05), (
        f"tổng xác suất = {total:.4f}, phải gần 1.0 — kiểm tra lại mẫu số"
    )
