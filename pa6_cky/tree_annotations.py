#!/usr/bin/env python3
"""PA6 — Nhị phân hoá cây + markovization.

    TODO #3 của đề nằm ở đây (vertical markovization).

Bản nhị phân hoá cho sẵn KHÔNG khái quát hoá grammar chút nào — nó chỉ tạo
các ký hiệu trung gian ghi nhớ chính xác chuỗi con đã thấy. Đề bài khuyên:
"chạy thử vài cây qua quá trình nhị phân hoá để hiểu chuyện gì đang xảy ra."
"""

from __future__ import annotations

from trees import Tree


class TreeAnnotations:
    # Đặt = 2 để bật vertical markovization bậc 2 (parent annotation).
    # Đề bài: cải thiện ~2% F1.
    VERTICAL_ORDER = 1

    # ----------------------------------------------------------------------
    @staticmethod
    def annotate_tree(unannotated_tree: Tree) -> Tree:
        """Biến đổi cây treebank thành cây nhị phân để học grammar."""
        if TreeAnnotations.VERTICAL_ORDER > 1:
            unannotated_tree = TreeAnnotations.vertical_markovize(unannotated_tree)
        return TreeAnnotations.binarize_tree(unannotated_tree)

    # ---------------------------------------------------------------------
    # CHO SẴN: nhị phân hoá
    # ---------------------------------------------------------------------

    @staticmethod
    def binarize_tree(tree: Tree) -> Tree:
        label = tree.label
        if tree.is_leaf():
            return Tree(label)
        if len(tree.children) == 1:
            return Tree(label, [TreeAnnotations.binarize_tree(tree.children[0])])
        intermediate_label = "@" + label + "->"
        intermediate_tree = TreeAnnotations._binarize_helper(tree, 0, intermediate_label)
        return Tree(label, intermediate_tree.children)

    @staticmethod
    def _binarize_helper(tree: Tree, num_children_generated: int, label: str) -> Tree:
        left_tree = tree.children[num_children_generated]
        children = [TreeAnnotations.binarize_tree(left_tree)]
        if num_children_generated < len(tree.children) - 1:
            right_tree = TreeAnnotations._binarize_helper(
                tree, num_children_generated + 1, label + "_" + left_tree.label
            )
            children.append(right_tree)
        return Tree(label, children)

    # ---------------------------------------------------------------------
    # TODO #3 — PHẦN CỦA BẠN
    # ---------------------------------------------------------------------

    @staticmethod
    def vertical_markovize(tree: Tree, parent_label: str | None = None) -> Tree:
        """Vertical markovization bậc 2 = parent annotation.

        Đổi nhãn mỗi non-terminal thành `NHÃN^CHA`:

            (S (NP ...) (VP ...))
            ->
            (S (NP^S ...) (VP^S ...))

        VÌ SAO NÓ GIÚP (video [6-2]/3 "PCFG Independence Assumptions"):
            PCFG giả định mỗi luật độc lập với ngữ cảnh. Giả định đó SAI.
            NP chủ ngữ (NP^S) và NP tân ngữ (NP^VP) có phân phối rất khác
            nhau — NP^S hay là đại từ, NP^VP hay có bổ ngữ. Parent annotation
            phá bỏ giả định độc lập bằng cách đưa cha vào nhãn.

        Đề bài: cải thiện ~2% F1 trên treebank.

        LƯU Ý:
            - KHÔNG đổi nhãn của lá (từ) và nên giữ nguyên preterminal
              (POS tag) — nếu đổi cả POS thì grammar sẽ thưa quá mức.
            - Nhãn gốc (ROOT/S ở đỉnh) không có cha, giữ nguyên.
            - Phải chạy TRƯỚC khi nhị phân hoá.

        Gợi ý cấu trúc:

            if tree.is_leaf() or tree.is_preterminal():
                return tree  (sao chép)
            new_label = tree.label if parent_label is None \\
                        else tree.label + "^" + parent_label
            children = [vertical_markovize(c, tree.label) for c in tree.children]
            return Tree(new_label, children)
        """
        # TODO: PA6 #3
        raise NotImplementedError("PA6 #3: cài vertical_markovize")

    # ---------------------------------------------------------------------
    # CHO SẴN: gỡ chú thích để đánh giá
    # ---------------------------------------------------------------------

    @staticmethod
    def unannotate_tree(annotated_tree: Tree) -> Tree:
        """Gỡ ký hiệu @ (nhị phân hoá) và ^ (markovization) để so với gold."""
        if annotated_tree.is_leaf():
            return Tree(annotated_tree.label)

        children: list[Tree] = []
        for child in annotated_tree.children:
            unannotated = TreeAnnotations.unannotate_tree(child)
            if child.label.startswith("@"):
                children.extend(unannotated.children)   # làm phẳng nút trung gian
            else:
                children.append(unannotated)

        label = annotated_tree.label
        if not annotated_tree.is_preterminal():
            label = label.split("^")[0]                 # gỡ parent annotation
        return Tree(label, children)
