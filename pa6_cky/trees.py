"""Cấu trúc cây + đọc/in định dạng Penn Treebank — HẠ TẦNG, không cần sửa.

Tương ứng `ling.Tree` và `ling.Trees.PennTreeRenderer` trong bản Java gốc.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Tree:
    label: str
    children: list["Tree"] = field(default_factory=list)

    # -- truy vấn ---------------------------------------------------------

    def is_leaf(self) -> bool:
        return not self.children

    def is_preterminal(self) -> bool:
        return len(self.children) == 1 and self.children[0].is_leaf()

    def get_yield(self) -> list[str]:
        """Danh sách từ (lá) theo thứ tự trái sang phải."""
        if self.is_leaf():
            return [self.label]
        out: list[str] = []
        for child in self.children:
            out.extend(child.get_yield())
        return out

    def get_preterminal_yield(self) -> list[str]:
        """Danh sách POS tag."""
        if self.is_preterminal():
            return [self.label]
        out: list[str] = []
        for child in self.children:
            out.extend(child.get_preterminal_yield())
        return out

    def constituents(self, start: int = 0) -> set[tuple[int, int, str]]:
        """Tập thành phần (start, end, label) — cơ sở để tính F1.

        Bỏ qua preterminal và lá: đánh giá parser tính trên thành phần cú
        pháp, không tính POS tag. Đây là quy ước chuẩn của EVALB.
        """
        if self.is_leaf() or self.is_preterminal():
            return set()
        out: set[tuple[int, int, str]] = set()
        pos = start
        for child in self.children:
            out |= child.constituents(pos)
            pos += len(child.get_yield())
        out.add((start, start + len(self.get_yield()), self.label))
        return out

    def __str__(self) -> str:
        return render(self)


def render(tree: Tree) -> str:
    """In theo định dạng Penn Treebank: (S (NP (NN cat)) (VP (VB sat)))"""
    if tree.is_leaf():
        return tree.label
    return "(" + tree.label + " " + " ".join(render(c) for c in tree.children) + ")"


def pretty(tree: Tree, indent: int = 0) -> str:
    """In cây nhiều dòng, dễ đọc khi debug."""
    pad = "  " * indent
    if tree.is_preterminal():
        return f"{pad}({tree.label} {tree.children[0].label})"
    if tree.is_leaf():
        return f"{pad}{tree.label}"
    inner = "\n".join(pretty(c, indent + 1) for c in tree.children)
    return f"{pad}({tree.label}\n{inner})"


def read_tree(text: str) -> Tree:
    """Đọc một cây từ chuỗi ngoặc đơn."""
    tokens = text.replace("(", " ( ").replace(")", " ) ").split()
    tree, pos = _read(tokens, 0)
    return tree


def _read(tokens: list[str], i: int) -> tuple[Tree, int]:
    if tokens[i] != "(":
        return Tree(tokens[i]), i + 1
    i += 1
    label = tokens[i]
    i += 1
    children: list[Tree] = []
    while tokens[i] != ")":
        child, i = _read(tokens, i)
        children.append(child)
    return Tree(label, children), i + 1


def read_trees(path) -> list[Tree]:
    """Đọc file chứa nhiều cây, mỗi cây một dòng (bỏ dòng trống)."""
    from pathlib import Path

    trees: list[Tree] = []
    for line in Path(path).read_text(encoding="utf-8", errors="ignore").splitlines():
        if line.strip():
            trees.append(read_tree(line.strip()))
    return trees
