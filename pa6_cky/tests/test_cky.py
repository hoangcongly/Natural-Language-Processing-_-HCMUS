"""Unit test PA6. Chạy: pytest pa6_cky/tests -q"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from cky_parser import CKYParser  # noqa: E402
from grammar import Grammar, Lexicon  # noqa: E402
from tree_annotations import TreeAnnotations  # noqa: E402
from trees import Tree, read_tree, read_trees, render  # noqa: E402

DATA = Path(__file__).resolve().parents[1] / "data"
MINI = DATA / "miniTest"


# --- hạ tầng: chạy được ngay ----------------------------------------------


def test_tree_roundtrip():
    s = "(ROOT (S (NP (DT the) (NN cat)) (VP (VBD sat))))"
    assert render(read_tree(s)) == s


def test_yield_and_preterminals():
    t = read_tree("(S (NP (DT the) (NN cat)) (VP (VBD sat)))")
    assert t.get_yield() == ["the", "cat", "sat"]
    assert t.get_preterminal_yield() == ["DT", "NN", "VBD"]


def test_constituents_exclude_preterminals():
    """Đánh giá parser tính trên thành phần cú pháp, KHÔNG tính POS tag."""
    t = read_tree("(S (NP (DT the) (NN cat)) (VP (VBD sat)))")
    labels = {label for _, _, label in t.constituents()}
    assert labels == {"S", "NP", "VP"}
    assert "DT" not in labels


def test_binarization_produces_at_most_two_children():
    t = read_tree("(ROOT (S (NP (DT a) (JJ big) (NN cat)) (VP (VBD sat))))")
    b = TreeAnnotations.binarize_tree(t)

    def check(node):
        assert len(node.children) <= 2, f"{node.label} có {len(node.children)} con"
        for c in node.children:
            check(c)

    check(b)


def test_binarize_then_unbinarize_is_identity():
    original = "(ROOT (S (NP (DT a) (JJ big) (NN cat)) (VP (VBD saw) (NP (DT the) (NN dog)))))"
    t = read_tree(original)
    back = TreeAnnotations.unannotate_tree(TreeAnnotations.binarize_tree(t))
    assert render(back) == original


def test_grammar_rejects_unbinarized_trees():
    t = read_tree("(ROOT (S (NP (DT a) (JJ big) (NN cat)) (VP (VBD sat))))")
    with pytest.raises(ValueError, match="chưa được nhị phân hoá"):
        Grammar([t])


def test_lexicon_handles_unknown_words():
    trees = read_trees(MINI / "train.trees")
    lex = Lexicon(trees)
    scores = lex.get_tag_scores("zzzunknownzzz")
    assert scores, "từ lạ phải có ít nhất một tag khả dĩ"
    assert all(s != float("-inf") for s in scores.values())


# --- phần bạn cài ---------------------------------------------------------


def test_vertical_markovization_adds_parent_labels():
    t = read_tree("(ROOT (S (NP (DT the) (NN cat)) (VP (VBD sat))))")
    try:
        m = TreeAnnotations.vertical_markovize(t)
    except NotImplementedError:
        pytest.skip("vertical_markovize chưa cài (TODO #3)")
    s = render(m)
    assert "NP^S" in s, "NP phải được gắn nhãn cha thành NP^S"
    assert "VP^S" in s
    assert "(DT the)" in s, "KHÔNG được gắn nhãn cha cho POS tag"


def test_markovization_is_reversible():
    t = read_tree("(ROOT (S (NP (DT the) (NN cat)) (VP (VBD sat))))")
    try:
        m = TreeAnnotations.vertical_markovize(t)
    except NotImplementedError:
        pytest.skip("vertical_markovize chưa cài")
    assert render(TreeAnnotations.unannotate_tree(m)) == render(t)


def test_minitest_parses_exactly():
    """YÊU CẦU CỦA ĐỀ: miniTest phải khớp CHÍNH XÁC cây gold."""
    parser = CKYParser()
    parser.train(read_trees(MINI / "train.trees"))
    gold = read_trees(MINI / "test.trees")[0]
    try:
        guess = parser.get_best_parse(gold.get_yield())
    except NotImplementedError:
        pytest.skip("get_best_parse chưa cài (TODO #1)")
    assert render(guess) == render(gold), (
        f"\nđoán: {render(guess)}\ngold: {render(gold)}"
    )


def test_unary_chains_are_closed():
    """Chuỗi unary ROOT -> S -> VP phải được đóng đầy đủ.

    Nếu bạn chỉ áp dụng unary một lượt, test này sẽ trượt.
    """
    trees = [read_tree("(ROOT (S (VP (VBD ran))))")] * 3
    parser = CKYParser()
    parser.train(trees)
    try:
        guess = parser.get_best_parse(["ran"])
    except NotImplementedError:
        pytest.skip("get_best_parse chưa cài")
    assert render(guess) == "(ROOT (S (VP (VBD ran))))", (
        f"chuỗi unary chưa được đóng hết: {render(guess)}"
    )
