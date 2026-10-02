#!/usr/bin/env python3
"""PA6 — CKY parser.

    Đề gốc: Other/Assignment/Week 6/Assignment Details.htm
    Bài giảng: [6-1] Probabilistic Parsing (5 bài, đặc biệt bài 3 "CKY Parsing"
               và bài 4 "CKY Example"), [6-2] Lexicalized Parsing
    Đọc: J+M chương 13-14

Đề bài nói: "Có đúng 3 chỗ trong code bạn phải tự điền."  Chúng là:

    #1  CKYParser.get_best_parse()        <- file này
    #2  unary closure trong chart          <- file này
    #3  TreeAnnotations.vertical_markovize <- tree_annotations.py

MỤC TIÊU:
    miniTest : khớp CHÍNH XÁC cây gold của câu test
    MASC     : F1 ~ 0.75, câu dài >= 20 từ chạy trong thời gian hợp lý

QUY TRÌNH BẮT BUỘC (đề nhấn mạnh): làm miniTest chạy đúng TRƯỚC, rồi mới
động vào treebank. miniTest chỉ có 3 câu train + 1 câu test, và được thiết
kế để có nhập nhằng PP-attachment.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from grammar import Grammar, Lexicon  # noqa: E402
from tree_annotations import TreeAnnotations  # noqa: E402
from trees import Tree  # noqa: E402

NEG_INF = float("-inf")
ROOT = "ROOT"


class Parser:
    """Giao diện parser — đúng như bản Java gốc: chỉ 2 method."""

    def train(self, trees: list[Tree]) -> None:
        raise NotImplementedError

    def get_best_parse(self, sentence: list[str]) -> Tree:
        raise NotImplementedError


class CKYParser(Parser):
    """⚠️ ĐÂY LÀ CLASS SCRIPT SUBMIT GỌI. Phải cài nó."""

    def __init__(self):
        self.grammar: Grammar | None = None
        self.lexicon: Lexicon | None = None

    # ----------------------------------------------------------------------

    def train(self, trees: list[Tree]) -> None:
        """Học Lexicon và Grammar từ treebank. CHO SẴN — không cần sửa."""
        self.lexicon = Lexicon(trees)
        annotated = [TreeAnnotations.annotate_tree(t) for t in trees]
        self.grammar = Grammar(annotated)

    # ----------------------------------------------------------------------
    # TODO #1 — CKY
    # ----------------------------------------------------------------------

    def get_best_parse(self, sentence: list[str]) -> Tree:
        """Trả về cây parse có xác suất cao nhất cho `sentence`.

        THUẬT TOÁN (video [6-1]/3, J+M 13.4):

        Chart là bảng tam giác trên: score[i][j][X] = log-prob cao nhất của
        một cây gốc X phủ đúng các từ i..j-1.

        Bước 1 — KHỞI TẠO (span độ dài 1):
            với mỗi vị trí i:
                với mỗi tag khả dĩ của words[i]:
                    score[i][i+1][tag] = lexicon.score_tagging(word, tag)
                áp dụng UNARY CLOSURE lên ô này          <- TODO #2

        Bước 2 — QUY HOẠCH ĐỘNG (span từ 2 đến n):
            với mỗi span, mỗi vị trí bắt đầu, mỗi điểm chia:
                với mỗi B trong ô trái, mỗi C trong ô phải:
                    với mỗi luật A -> B C:
                        score = score_B + score_C + logP(A->B C)
                        giữ lại nếu tốt hơn giá trị hiện có của A
                áp dụng UNARY CLOSURE                    <- TODO #2

        Bước 3 — TRUY VẾT:
            dựng cây từ backpointer, bắt đầu từ ROOT ở ô [0][n],
            rồi gọi TreeAnnotations.unannotate_tree() để gỡ @ và ^.

        HIỆU NĂNG (đề yêu cầu câu 20 từ chạy trong thời gian hợp lý):
            - Duyệt theo LUẬT chứ đừng duyệt theo mọi cặp ký hiệu:
              dùng grammar.get_binary_rules_by_left_child(B) thay vì
              lặp qua toàn bộ tập ký hiệu.
            - Bỏ qua ô rỗng ngay từ đầu.
            - Dùng dict thưa cho mỗi ô, đừng dùng mảng đặc kích thước |states|.
            - Java đạt ~5s cho câu 20 từ; Python sẽ chậm hơn đáng kể — đó là
              điều đề bài đã lường trước.

        BẪY LỚN NHẤT: unary closure. Nếu bỏ qua nó, bạn sẽ không parse được
        những cây có chuỗi như S -> VP hay NP -> NNP. Nếu cài sai (không lặp
        đến điểm bất động), bạn sẽ bỏ lỡ các chuỗi unary dài.
        """
        # TODO: PA6 #1
        raise NotImplementedError("PA6 #1: cài CKYParser.get_best_parse")

    # ----------------------------------------------------------------------
    # TODO #2 — Unary closure
    # ----------------------------------------------------------------------

    def apply_unary_closure(self, cell: dict, back: dict) -> None:
        """Áp dụng luật unary trong MỘT ô chart cho tới điểm bất động.

        Vì sao cần lặp: grammar có thể chứa chuỗi unary như

            ROOT -> S -> VP -> VB

        Một lượt duy nhất chỉ bắt được một bậc. Phải lặp cho tới khi không
        còn ô nào được cải thiện.

        Args:
            cell: dict {ký hiệu: log-prob} cho ô này, SỬA TẠI CHỖ
            back: dict {ký hiệu: backpointer} cho ô này, SỬA TẠI CHỖ

        Gợi ý:
            added = True
            while added:
                added = False
                for child, child_score in list(cell.items()):
                    for rule in self.grammar.get_unary_rules_by_child(child):
                        score = child_score + rule.score
                        if score > cell.get(rule.parent, NEG_INF):
                            cell[rule.parent] = score
                            back[rule.parent] = ("unary", child)
                            added = True

        Cẩn thận vòng lặp vô hạn nếu grammar có chu trình unary với xác suất
        1.0. Điều kiện "chỉ cập nhật khi TỐT HƠN" đã đủ chặn, vì log-prob
        luôn < 0 nên score giảm dần qua mỗi bậc.
        """
        # TODO: PA6 #2
        raise NotImplementedError("PA6 #2: cài apply_unary_closure")


# ==========================================================================
# Baseline — CHO SẴN, để đối chiếu
# ==========================================================================


class BaselineParser(Parser):
    """Parser 'tệ một cách ngoạn mục' mà đề bài mô tả.

    Gán mỗi từ tag khả dĩ nhất (unigram tagger), rồi tìm chuỗi tag đó trong
    tập train. Khớp chính xác thì trả về cây train tương ứng; không khớp thì
    dựng cây phân nhánh phải với nhãn chọn theo độ dài span.

    Đề bài: "Nếu nghe có vẻ là một cách parse kỳ quặc (và tệ hại), thì đúng
    là vậy, và bạn sẽ đưa ra giải pháp tốt hơn."
    """

    def __init__(self):
        self.known_parses: dict[str, dict[str, int]] = {}
        self.span_to_categories: dict[int, dict[str, int]] = {}
        self.lexicon: Lexicon | None = None

    def train(self, trees: list[Tree]) -> None:
        self.lexicon = Lexicon(trees)
        self.known_parses = {}
        self.span_to_categories = {}
        for tree in trees:
            tags = " ".join(tree.get_preterminal_yield())
            self.known_parses.setdefault(tags, {})
            key = str(tree)
            self.known_parses[tags][key] = self.known_parses[tags].get(key, 0) + 1
            self._tally_spans(tree, 0)

    def _tally_spans(self, tree: Tree, start: int) -> None:
        if tree.is_leaf() or tree.is_preterminal():
            return
        length = len(tree.get_yield())
        self.span_to_categories.setdefault(length, {})
        self.span_to_categories[length][tree.label] = (
            self.span_to_categories[length].get(tree.label, 0) + 1
        )
        pos = start
        for child in tree.children:
            self._tally_spans(child, pos)
            pos += len(child.get_yield())

    def _best_tags(self, sentence: list[str]) -> list[str]:
        out = []
        for word in sentence:
            scores = self.lexicon.get_tag_scores(word)
            out.append(max(scores, key=scores.get) if scores else "NN")
        return out

    def _best_label(self, length: int) -> str:
        table = self.span_to_categories.get(length)
        return max(table, key=table.get) if table else "X"

    def get_best_parse(self, sentence: list[str]) -> Tree:
        from trees import read_tree

        tags = self._best_tags(sentence)
        key = " ".join(tags)
        if key in self.known_parses:
            best = max(self.known_parses[key], key=self.known_parses[key].get)
            return read_tree(best)
        return self._right_branch(sentence, tags, 0)

    def _right_branch(self, sentence: list[str], tags: list[str], i: int) -> Tree:
        leaf = Tree(tags[i], [Tree(sentence[i])])
        if i == len(sentence) - 1:
            return leaf
        rest = self._right_branch(sentence, tags, i + 1)
        return Tree(self._best_label(len(sentence) - i), [leaf, rest])
