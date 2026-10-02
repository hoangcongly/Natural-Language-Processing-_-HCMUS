"""Unit test PA5 — kiểm tra grammar hợp lệ. Chạy: pytest pa5_pcfg/tests -q"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pcfg_tool import NEG_INF, START, Grammar, parse_sentence  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
GRAMMARS = [ROOT / "S1.gr", ROOT / "S2.gr", ROOT / "Vocab.gr"]
DEV = ROOT / "data" / "dev.sen"
ALLOWED = ROOT / "data" / "allowed_words.txt"


@pytest.fixture(scope="module")
def grammar():
    return Grammar(GRAMMARS)


def test_start_has_both_subgrammars(grammar):
    """Đề bài BẮT BUỘC có START -> S1 và START -> S2."""
    children = {c for c, _ in grammar.rules[START]}
    assert ("S1",) in children, "thiếu luật START -> S1"
    assert ("S2",) in children, "thiếu luật START -> S2"


def test_no_forbidden_words(grammar):
    """Đề CẤM thêm terminal mới ngoài danh sách cho phép."""
    allowed = set(ALLOWED.read_text(encoding="utf-8").split())
    extra = grammar.terminals - allowed
    assert not extra, f"grammar chứa từ ngoài danh sách: {sorted(extra)}"


def test_every_allowed_word_is_generable(grammar):
    """Từ được phép nhưng grammar không sinh ra = perplexity vô cực nếu nó
    xuất hiện trong test set."""
    allowed = set(ALLOWED.read_text(encoding="utf-8").split())
    missing = allowed - grammar.terminals
    assert not missing, f"grammar không sinh được: {sorted(missing)}"


def test_every_dev_sentence_parses(grammar):
    """YÊU CẦU SỐNG CÒN: không câu nào được có xác suất 0.

    Đề bài: 'Điểm của bạn sẽ trở nên tệ vô hạn nếu bạn từng gán xác suất 0
    cho một câu nào đó.' Đây là việc của S2.
    """
    failures = []
    for line in DEV.read_text(encoding="utf-8").splitlines():
        words = line.split()
        if not words:
            continue
        lp, _ = parse_sentence(words, grammar)
        if lp == NEG_INF:
            failures.append(line)
    assert not failures, f"{len(failures)} câu không parse được:\n" + "\n".join(failures)


def test_s2_accepts_arbitrary_word_salad(grammar):
    """S2 phải sinh được MỌI chuỗi từ, kể cả chuỗi vô nghĩa."""
    salad = ". the the drinks Arthur Arthur of of".split()
    lp, _ = parse_sentence(salad, grammar)
    assert lp != NEG_INF, "S2 không phủ được chuỗi từ tuỳ ý — sửa S2 ngay"


def test_no_zero_or_negative_weights():
    """Grammar._read đã chặn, test này ghi lại yêu cầu đó cho rõ ràng."""
    for path in GRAMMARS:
        for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            line = raw.split("#")[0].strip()
            if not line:
                continue
            w = line.split("\t")[0].strip()
            assert float(w) > 0, f"{path.name}:{lineno} trọng số phải > 0"
