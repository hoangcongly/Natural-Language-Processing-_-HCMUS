"""Chuẩn hoá văn bản Hán Nôm theo đúng quy tắc đếm ký tự của công cụ gán nhãn."""
from __future__ import annotations

import difflib
import unicodedata
from dataclasses import dataclass

try:  # tách theo grapheme cluster giống công cụ; fallback theo code point
    import regex as _regex
except ModuleNotFoundError:  # pragma: no cover
    _regex = None

MISSING_TOKEN = "MISS"


class HanNomText:
    """Bộ chuẩn hoá: bỏ khoảng trắng và dấu câu, giữ ngoặc và ký hiệu ``@``.

    Quy tắc sao chép từ ``gradio/annotation/text_alignment.py`` của công cụ để
    số ký tự đếm được trong báo cáo trùng khớp số ký tự mà công cụ hiển thị.
    """

    @staticmethod
    def _keep(ch: str) -> bool:
        if ch in "()" or ch.isspace():
            return False
        cat = unicodedata.category(ch)
        return ch == "@" or cat in {"Ps", "Pe", "Pi", "Pf"} or not cat.startswith("P")

    @classmethod
    def normalize(cls, text: str) -> str:
        return "".join(c for c in unicodedata.normalize("NFC", text) if cls._keep(c))

    @classmethod
    def characters(cls, text: str) -> list[str]:
        norm = cls.normalize(text)
        if _regex is not None:
            return _regex.findall(r"\X", norm)
        return list(norm)


@dataclass(frozen=True)
class TextEdit:
    """Một thay đổi ký tự giữa văn bản JSON gốc và văn bản đã kiểm tra."""

    kind: str          # insert | delete | replace
    before: str
    after: str
    context: str       # vài ký tự đứng trước để định vị

    def describe(self) -> str:
        if self.kind == "insert":
            return f"thêm 「{self.after}」"
        if self.kind == "delete":
            return f"xoá 「{self.before}」"
        text = f"「{self.before}」→「{self.after}」"
        if unicodedata.normalize("NFKC", self.before) == self.after:
            # hai ký tự trông giống hệt nhau, chỉ khác mã -> ghi rõ code point
            text += " (U+%04X→U+%04X)" % (ord(self.before[0]), ord(self.after[0]))
        return text


class TextDiffer:
    """So sánh hai văn bản theo chuỗi ký tự đã chuẩn hoá."""

    def __init__(self, context: int = 3) -> None:
        self.context = context

    def diff(self, original: str, revised: str) -> list[TextEdit]:
        a = HanNomText.characters(original)
        b = HanNomText.characters(revised)
        edits: list[TextEdit] = []
        matcher = difflib.SequenceMatcher(None, a, b, autojunk=False)
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == "equal":
                continue
            ctx = "".join(a[max(0, i1 - self.context):i1])
            edits.append(TextEdit(tag, "".join(a[i1:i2]), "".join(b[j1:j2]), ctx))
        return edits
