"""Unit test cho PA1.

Chạy: pytest pa1_spamlord/tests -q

Mỗi khi bạn thêm một pattern mới vào spamlord.py, THÊM MỘT CASE VÀO ĐÂY
trước. Test-first giúp bạn không phá vỡ pattern cũ khi thêm pattern mới —
đây chính là phần "bài bản" của bài này.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from spamlord import process_file  # noqa: E402


def extract(text: str, kind: str) -> set[str]:
    return {v for _, k, v in process_file("t", text.splitlines()) if k == kind}


# --- email: các case phải PASS ngay từ starter code ------------------------


def test_plain_email():
    assert "jurafsky@stanford.edu" in extract("jurafsky@stanford.edu", "e")


def test_email_is_lowercased():
    assert "jurafsky@stanford.edu" in extract("Jurafsky@Stanford.EDU", "e")


# --- email: các case đã cài đặt hoàn chỉnh --------------------------------


def test_email_at_in_parens():
    assert "jurafsky@cs.stanford.edu" in extract("jurafsky(at)cs.stanford.edu", "e")


def test_email_spelled_out():
    text = "jurafsky at csli dot stanford dot edu"
    assert "jurafsky@csli.stanford.edu" in extract(text, "e")


def test_email_javascript_obfuscate():
    text = "<script>obfuscate('stanford.edu','jurafsky')</script>"
    assert "jurafsky@stanford.edu" in extract(text, "e")


def test_email_where_dom():
    assert "engler@stanford.edu" in extract("engler WHERE stanford DOM edu", "e")


def test_email_html_entity():
    assert "ada@graphics.stanford.edu" in extract("ada&#x40;graphics.stanford.edu", "e")


def test_email_followed_by():
    text = "dabo (followed by &ldquo;@cs.stanford.edu&rdquo;)"
    assert "dabo@cs.stanford.edu" in extract(text, "e")


def test_email_hyphenated():
    assert "dlwh@stanford.edu" in extract("d-l-w-h-@-s-t-a-n-f-o-r-d-.-e-d-u", "e")


def test_email_spelled_out_dt():
    assert "ullman@cs.stanford.edu" in extract("ullman at cs.stanford dt edu", "e")


def test_email_spelled_out_no_dot():
    assert "pal@cs.stanford.edu" in extract("pal at cs stanford edu", "e")


def test_email_semicolon():
    assert "jks@robotics.stanford.edu" in extract("jks at robotics;stanford;edu", "e")


# --- phone: các case đã cài đặt hoàn chỉnh --------------------------------


def test_phone_parens():
    assert "650-723-0293" in extract("Phone: (650) 723-0293", "p")


def test_phone_dashes():
    assert "650-723-0293" in extract("TEL +1-650-723-0293", "p")


def test_phone_no_space_after_paren():
    assert "650-723-1614" in extract("(650)723-1614", "p")


def test_phone_html_entities():
    text = "TEL +1&thinsp;650&thinsp;723&thinsp;0293"
    assert "650-723-0293" in extract(text, "p")


def test_phone_dots():
    assert "650-723-0293" in extract("650.723.0293", "p")


# --- chống false positive -------------------------------------------------


def test_year_range_is_not_a_phone():
    """'1992-1996 2001' không được nhận nhầm thành số điện thoại."""
    assert extract("Worked 1992-1996 2001 at Stanford", "p") == set()


def test_blacklist_email():
    """Server log emails không được nhận."""
    assert extract("sent from server@cs.stanford.edu at 12:00", "e") == set()

