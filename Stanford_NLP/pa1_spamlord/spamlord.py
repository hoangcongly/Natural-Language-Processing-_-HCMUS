#!/usr/bin/env python3
"""PA1 — Spamlord: trích email và số điện thoại từ trang web.

    Đề gốc: Other/Assignment/Week 1/Assignment Details.htm
    Bài giảng: [1-2] Basic Text Processing, video 1 & 2 (Regular Expressions)
    Đọc: J+M 2.1

MỤC TIÊU: False Positives = 0 VÀ False Negatives = 0 trên dev set.

Dạng chuẩn hoá bắt buộc:
    email  ->  user@example.com     (chữ thường)
    phone  ->  650-555-1234         (chỉ Bắc Mỹ, bỏ mã quốc gia +1)

CHIẾN LƯỢC (đọc kỹ trước khi code):
    Đừng viết MỘT regex khổng lồ. Viết nhiều regex nhỏ, mỗi cái bắt đúng
    MỘT kiểu che giấu, rồi hợp kết quả lại và khử trùng lặp. Như vậy khi
    một pattern gây false positive bạn biết ngay là pattern nào.

    Các kiểu che giấu cần xử lý (không giới hạn ở đây — test set ẩn còn
    nhiều kiểu khác, hãy tự tìm thêm trên web):
        jurafsky@stanford.edu
        jurafsky(at)cs.stanford.edu
        jurafsky at csli dot stanford dot edu
        jurafsky WHERE stanford DOM edu
        obfuscate('stanford.edu','jurafsky')        <- JavaScript
        TEL +1-650-723-0293
        Phone: (650) 723-0293
        +1&thinsp;650&thinsp;723&thinsp;0293        <- HTML entity

    KHÔNG cần xử lý: ảnh, "first name"@cs.stanford.edu, hoặc câu kiểu
    "try the simplest address that makes sense".
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common.corpus import iter_files, read_lines  # noqa: E402

# ==========================================================================
# PHẦN CỦA BẠN — thêm pattern vào hai danh sách dưới đây
# ==========================================================================
#
# Mỗi phần tử là một cặp (regex đã compile, hàm chuẩn hoá).
# Hàm chuẩn hoá nhận re.Match và trả về chuỗi ở dạng chuẩn.

EMAIL_PATTERNS: list[tuple[re.Pattern, callable]] = [
    # --- pattern khởi tạo sẵn (giống starter code gốc) ---------------------
    # Bắt được: nass@stanford.edu
    # KHÔNG bắt được: mọi dạng che giấu. Đó là việc của bạn.
    (
        re.compile(r"([A-Za-z0-9._%+-]+)@([A-Za-z0-9.-]+\.[A-Za-z]{2,})"),
        lambda m: f"{m.group(1)}@{m.group(2)}",
    ),
    # Dạng "user (at) domain"
    (
        re.compile(r"([A-Za-z0-9._%+-]+)\s*\(at\)\s*([A-Za-z0-9.-]+\.[A-Za-z]{2,})"),
        lambda m: f"{m.group(1)}@{m.group(2)}",
    ),
    # Dạng "user at domain dot edu" (hỗ trợ nhiều cấp subdomain dot)
    (
        re.compile(r"([A-Za-z0-9._%+-]+)\s*at\s*((?:[A-Za-z0-9.-]+\s*dot\s*)+[A-Za-z]{2,})"),
        lambda m: f"{m.group(1)}@{m.group(2).replace(' dot ', '.').replace(' ','')}",
    ),
    # Dạng JavaScript obfuscate('domain','user') -> đảo tham số
    (
        re.compile(r"obfuscate\(\s*'([^']+)'\s*,\s*'([^']+)'\s*\)"),
        lambda m: f"{m.group(2)}@{m.group(1)}",
    ),
    # Các dạng che giấu biến thể khác trên dev set:
    (
        re.compile(r"([A-Za-z0-9._%+-]+)\s*@\s*([A-Za-z0-9.-]+\.[A-Za-z]{2,})"),
        lambda m: f"{m.group(1)}@{m.group(2)}",
    ),
    (
        re.compile(r"([A-Za-z0-9._%+-]+)\s*\(followed by\s*.*?@([A-Za-z0-9.-]+\.[A-Za-z]{2,})"),
        lambda m: f"{m.group(1)}@{m.group(2)}",
    ),
    (
        re.compile(r"([A-Za-z0-9._%+-]+)-@-([A-Za-z0-9.-]+)"),
        lambda m: f"{m.group(1).replace('-','')}@{m.group(2).replace('-','')}",
    ),
    (
        re.compile(r"([A-Za-z0-9._%+-]+)\s*WHERE\s*([A-Za-z0-9.-]+)\s*DOM\s*([A-Za-z]{2,})"),
        lambda m: f"{m.group(1)}@{m.group(2)}.{m.group(3)}",
    ),
    (
        re.compile(r"([A-Za-z0-9._%+-]+)\s*at\s*([A-Za-z0-9.-]+)\;([A-Za-z0-9]+)\;([A-Za-z]{2,})"),
        lambda m: f"{m.group(1)}@{m.group(2)}.{m.group(3)}.{m.group(4)}",
    ),
    (
        re.compile(r"\s*([A-Za-z0-9._%+-]+)\s+at\s+([A-Za-z0-9.-]+\.[A-Za-z]{2,})"),
        lambda m: f"{m.group(1)}@{m.group(2)}",
    ),
    (
        re.compile(r"([A-Za-z0-9._%+-]+)&#x40;([A-Za-z0-9.-]+\.[A-Za-z]{2,})"),
        lambda m: f"{m.group(1)}@{m.group(2)}",
    ),
    (
        re.compile(r"([A-Za-z0-9._%+-]+)\s+at\s+([A-Za-z0-9.-]+)\s+dt\s+([A-Za-z]{2,})"),
        lambda m: f"{m.group(1)}@{m.group(2)}.{m.group(3)}",
    ),
    (
        re.compile(r"([A-Za-z0-9._%+-]+)\s+at\s+((?!dot\b|dt\b)[A-Za-z0-9-]+)\s+((?!dot\b|dt\b)[A-Za-z0-9-]+)\s+(edu)\b"),
        lambda m: f"{m.group(1)}@{m.group(2)}.{m.group(3)}.{m.group(4)}",
    ),
]

PHONE_PATTERNS: list[tuple[re.Pattern, callable]] = [
    # --- pattern khởi tạo sẵn ---------------------------------------------
    # Bắt được: (650) 723-0293  và  650-723-0293
    (
        re.compile(r"(?<!\d)\(?(\d{3})\)?[ -]+(\d{3})[ -]+(\d{4})(?!\d)"),
        lambda m: f"{m.group(1)}-{m.group(2)}-{m.group(3)}",
    ),
    # Dạng không có dấu cách sau ngoặc đóng: (650)723-1614
    (
        re.compile(r"(?<!\d)\((\d{3})\)[ -]*(\d{3})[ -]+(\d{4})(?!\d)"),
        lambda m: f"{m.group(1)}-{m.group(2)}-{m.group(3)}",
    ),
    # Dạng dấu chấm: 650.723.0293
    (
        re.compile(r"(?<!\d)(\d{3})\.(\d{3})\.(\d{4})(?!\d)"),
        lambda m: f"{m.group(1)}-{m.group(2)}-{m.group(3)}",
    ),
    # Dạng mã HTML entity hoặc +1: TEL +1&thinsp;650&thinsp;723&thinsp;0293
    (
        re.compile(r"(?<!\d)(?:\+?1)?(?:&thinsp;|&nbsp;|\s|-)*\(?(\d{3})\)?(?:&thinsp;|&nbsp;|\s|-)+(\d{3})(?:&thinsp;|&nbsp;|\s|-)+(\d{4})(?!\d)"),
        lambda m: f"{m.group(1)}-{m.group(2)}-{m.group(3)}",
    ),
]

# Các domain/địa chỉ rác cần loại bỏ để tránh false positive.
# Gợi ý: sau khi chạy evaluate.py, nhìn mục False Positives rồi bổ sung vào đây.
EMAIL_BLACKLIST: set[str] = {
    "server@cs.stanford.edu",
    "server@infolab.stanford.edu",
}


def normalize_email(email: str) -> str:
    """Chuẩn hoá email về dạng so sánh được (autograder gốc hạ chữ thường)."""
    return email.lower().strip(" .,;:")


def process_file(name: str, lines: list[str]) -> list[tuple[str, str, str]]:
    """Trích mọi email và số điện thoại từ một file.

    Args:
        name:  tên file (không đường dẫn) — dùng làm cột đầu của kết quả.
        lines: nội dung file, mỗi phần tử một dòng.

    Returns:
        List các bộ (tên_file, 'e'|'p', giá_trị_đã_chuẩn_hoá).
        Thứ tự không quan trọng; trùng lặp sẽ bị loại ở bước đánh giá.
    """
    results: list[tuple[str, str, str]] = []

    for line in lines:
        for pattern, render in EMAIL_PATTERNS:
            for match in pattern.finditer(line):
                email = normalize_email(render(match))
                if email and email not in EMAIL_BLACKLIST:
                    results.append((name, "e", email))

        for pattern, render in PHONE_PATTERNS:
            for match in pattern.finditer(line):
                results.append((name, "p", render(match)))

    return results


# ==========================================================================
# Từ đây trở xuống là hạ tầng — bạn không cần sửa
# ==========================================================================


def process_dir(data_path: str | Path) -> list[tuple[str, str, str]]:
    """Chạy process_file trên mọi file trong thư mục dev."""
    found: list[tuple[str, str, str]] = []
    for path in iter_files(data_path):
        found.extend(process_file(path.name, read_lines(path, strip=False)))
    return found


def load_gold(gold_path: str | Path) -> list[tuple[str, str, str]]:
    """Đọc devGOLD: mỗi dòng 'tênfile <space> e|p <space> giá trị'."""
    gold: list[tuple[str, str, str]] = []
    for line in read_lines(gold_path):
        if not line:
            continue
        parts = line.split()
        if len(parts) != 3:
            raise ValueError(f"dòng gold sai định dạng: {line!r}")
        name, kind, value = parts
        gold.append((name, kind, value.lower() if kind == "e" else value))
    return gold


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    dev = sys.argv[1] if len(sys.argv) > 1 else here / "data" / "dev"
    for item in sorted(process_dir(dev)):
        print("\t".join(item))
