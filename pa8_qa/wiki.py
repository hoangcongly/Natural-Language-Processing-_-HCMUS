#!/usr/bin/env python3
"""PA8 Phần 1 — Question Answering với Wikipedia (13 điểm).

    Đề gốc: Other/Assignment/Week 8/Assignment Details.htm
    Bài giảng: [4-3] Relation Extraction, [8-2] Question Answering
    Đọc: J+M chương 23 (tr.778-787); Ferrucci 2010 "Building Watson"

NHIỆM VỤ: trả lời câu hỏi SPOUSE-OF(x, y) bằng relation extraction từ
Wikipedia. Cho tên VỢ, tìm tên CHỒNG.

Đề yêu cầu DÙNG CẢ HAI phương pháp:

    use_infobox=True   -> CHỈ dùng Infobox có cấu trúc
    use_infobox=False  -> CHỈ dùng text pattern kiểu Hearst (1992)

⚠️ Đề cảnh báo rõ: "Dùng Infobox khi use_infobox=False có thể khiến điểm
   thấp hơn dự kiến, kể cả khi bạn test cục bộ thấy điểm tốt."
   Tức là họ CÓ kiểm tra. Đừng gian lận.

Trả lời theo format Jeopardy: "Who is Arnold Schwarzenegger?"

⚠️ CÁCH TÍNH ĐIỂM QUYẾT ĐỊNH CHIẾN LƯỢC:

        đúng      -> +1
        sai       -> -1      ⬅ ĐOÁN SAI BỊ PHẠT
        No Answer ->  0

    Vì vậy: ƯU TIÊN PRECISION HƠN RECALL. Khi không chắc, trả 'No Answer'.
    Một hệ thống trả lời 5 câu đúng hết (+5) hơn hẳn hệ thống trả lời 10 câu
    với 7 đúng 3 sai (+4).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

NO_ANSWER = "No Answer"


class WikiQA:
    def process_file(
        self, wiki_path: str | Path, wives: list[str], use_infobox: bool
    ) -> dict[str, str]:
        """Tìm chồng cho từng người vợ.

        Args:
            wiki_path:   đường dẫn small-wiki.xml
            wives:       danh sách tên vợ (từ wives.txt)
            use_infobox: True  -> chỉ dùng Infobox
                         False -> chỉ dùng text pattern

        Returns:
            dict {tên vợ: tên chồng hoặc NO_ANSWER}
            (harness sẽ tự bọc thành "Who is <chồng>?")

        ---------------------------------------------------------------
        PHƯƠNG PHÁP 1 — INFOBOX (use_infobox=True)
        ---------------------------------------------------------------
        Infobox là dữ liệu CÓ CẤU TRÚC ở đầu bài Wikipedia:

            {{Infobox Governor
            |name = Arnold Schwarzenegger
            ...
            |spouse = {{nowrap|[[Maria Shriver]] (1986&ndash;present)}}

        Đề nói regex là đủ. Các bước:
            1. Tách XML thành từng <page>, lấy <title> và nội dung <text>
            2. Tìm dòng bắt đầu bằng `|spouse` hoặc `| spouse`
            3. Bóc tên ra khỏi markup wiki:
                 [[Maria Shriver]]              -> Maria Shriver
                 [[Maria Shriver|Maria]]        -> Maria Shriver (lấy vế TRÁI)
                 {{nowrap|[[X]] (1986-present)}} -> X
                 {{marriage|X|1986}}            -> X
            4. Nếu spouse khớp một tên trong `wives` -> chồng là <title> trang đó

        ---------------------------------------------------------------
        PHƯƠNG PHÁP 2 — TEXT PATTERN (use_infobox=False)
        ---------------------------------------------------------------
        Pattern kiểu Hearst (1992), video [4-3]/2:

            X is married to Y
            X, who married Y
            X and his wife Y
            X's wife Y
            Y is the wife of X
            X married Y in 1986

        Ví dụ của đề:
            "Ingrid Selberg is married to playwright [[Mustapha Matura]]."
            -> Ingrid Selberg / Mustapha Matura

        Chú ý ví dụ trên: giữa "to" và tên chồng có chèn từ "playwright".
        Pattern của bạn phải chịu được vài từ đệm như vậy.

        Đề cho phép dùng thêm thuộc tính khác của document, ví dụ TIÊU ĐỀ
        bài viết. Nhưng CẤM dùng thông tin ngoài (như seed set quan hệ).

        ---------------------------------------------------------------
        BẪY: KHỚP TÊN
        ---------------------------------------------------------------
        Đề nói: "tên người vợ có thể xuất hiện trong small-wiki.xml ở dạng
        hơi khác so với trong wives.txt, nên bạn cần nghĩ ra cách sáng tạo
        để liên kết hai bên."

        Các dạng lệch thường gặp:
            - dấu phụ:    "Björk" vs "Bjork"
            - tên đệm:    "Maria Owings Shriver" vs "Maria Shriver"
            - hậu tố:     "Maria Shriver (journalist)"
            - HTML entity: "&amp;", "&ndash;"

        Bạn đã có công cụ cho việc này từ Tuần 1:
            from common.edit_distance import damerau_levenshtein, min_edit_distance
        """
        # TODO: PA8 phần 1
        raise NotImplementedError("PA8 Phần 1: cài WikiQA.process_file")


# ==========================================================================
# Hạ tầng — không cần sửa
# ==========================================================================

PAGE_RE = re.compile(r"<page>(.*?)</page>", re.S)
TITLE_RE = re.compile(r"<title>(.*?)</title>", re.S)
TEXT_RE = re.compile(r"<text[^>]*>(.*?)</text>", re.S)


def iter_pages(wiki_path: str | Path):
    """Duyệt từng trang trong small-wiki.xml, yield (title, text).

    Dùng regex thay vì XML parser vì file wiki dump không phải lúc nào cũng
    well-formed — đề bài cũng ngầm giả định cách này.
    """
    content = Path(wiki_path).read_text(encoding="utf-8", errors="ignore")
    for block in PAGE_RE.findall(content):
        title_m = TITLE_RE.search(block)
        text_m = TEXT_RE.search(block)
        if title_m:
            yield title_m.group(1).strip(), (text_m.group(1) if text_m else "")


def format_jeopardy(husband: str) -> str:
    """Bọc câu trả lời theo format Jeopardy."""
    return NO_ANSWER if husband == NO_ANSWER or not husband else f"Who is {husband}?"


def load_wives(path: str | Path) -> list[str]:
    return [ln.strip() for ln in Path(path).read_text(encoding="utf-8").splitlines() if ln.strip()]


def load_gold(path: str | Path) -> dict[str, list[str]]:
    """gold.txt: mỗi dòng `Tên vợ<TAB>Đáp án 1|Đáp án 2|...`

    Nhiều đáp án vì (theo đề) một số người vợ có nhiều chồng, hoặc tên chồng
    xuất hiện ở nhiều dạng khác nhau trong small-wiki.xml.
    """
    gold: dict[str, list[str]] = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        wife, _, answers = line.partition("\t")
        gold[wife.strip()] = [a.strip() for a in answers.split("|") if a.strip()]
    return gold
