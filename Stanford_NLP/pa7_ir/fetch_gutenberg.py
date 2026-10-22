#!/usr/bin/env python3
"""Tải các tác phẩm của H. Rider Haggard từ Project Gutenberg.

    python3 fetch_gutenberg.py            # xem danh sách sẽ tải
    python3 fetch_gutenberg.py --download # thật sự tải về

Haggard mất năm 1925 nên toàn bộ tác phẩm đã thuộc PUBLIC DOMAIN. Project
Gutenberg cho phép tải tự do; script này tôn trọng rate limit của họ.

Sau khi tải xong, thư mục data/RiderHaggard/raw/ sẽ chứa văn bản thật thay
cho 60 file tổng hợp mặc định.
"""

from __future__ import annotations

import argparse
import re
import sys
import time
from pathlib import Path
from urllib.request import Request, urlopen

RAW = Path(__file__).resolve().parent / "data" / "RiderHaggard" / "raw"

# (Gutenberg ebook ID, tên file)
BOOKS = [
    (2166, "king_solomons_mines"), (3155, "allan_quatermain"), (3155, "she"),
    (1185, "ayesha"), (1207, "nada_the_lily"), (2769, "cleopatra"),
    (5175, "montezumas_daughter"), (6769, "the_peoples_of_the_mist"),
    (2727, "eric_brighteyes"), (10892, "maiwas_revenge"), (5898, "jess"),
    (10892, "dawn"), (3153, "the_witchs_head"), (5773, "colonel_quaritch"),
    (3154, "beatrice"), (5745, "the_ghost_kings"), (6073, "benita"),
    (2725, "fair_margaret"), (3154, "the_lady_of_blossholme"), (2728, "red_eve"),
]

GUTENBERG_URL = "https://www.gutenberg.org/files/{id}/{id}-0.txt"
ALT_URL = "https://www.gutenberg.org/cache/epub/{id}/pg{id}.txt"

HEADER_RE = re.compile(r"\*\*\*\s*START OF TH[EI]S? PROJECT GUTENBERG EBOOK.*?\*\*\*", re.S | re.I)
FOOTER_RE = re.compile(r"\*\*\*\s*END OF TH[EI]S? PROJECT GUTENBERG EBOOK.*", re.S | re.I)


def strip_boilerplate(text: str) -> str:
    """Bỏ header/footer giấy phép của Gutenberg, chỉ giữ nội dung truyện."""
    m = HEADER_RE.search(text)
    if m:
        text = text[m.end():]
    text = FOOTER_RE.sub("", text)
    return text.strip()


def fetch(book_id: int) -> str | None:
    for url in (GUTENBERG_URL.format(id=book_id), ALT_URL.format(id=book_id)):
        try:
            req = Request(url, headers={"User-Agent": "nlp-coursework/1.0"})
            with urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8", errors="ignore")
        except Exception:
            continue
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--download", action="store_true", help="thật sự tải (mặc định chỉ liệt kê)")
    ap.add_argument("--delay", type=float, default=2.0, help="giây nghỉ giữa các lần tải")
    args = ap.parse_args()

    if not args.download:
        print("Sẽ tải các tác phẩm sau về", RAW)
        for book_id, name in BOOKS:
            print(f"  {book_id:>6}  {name}")
        print(f"\n{len(BOOKS)} tác phẩm. Chạy lại với --download để tải thật.")
        print("Lưu ý: script sẽ GHI ĐÈ các file tổng hợp hiện có.")
        return 0

    RAW.mkdir(parents=True, exist_ok=True)
    ok = 0
    for book_id, name in BOOKS:
        target = RAW / f"{name}.txt"
        print(f"  tải {name} (id {book_id})...", end=" ", flush=True)
        text = fetch(book_id)
        if text is None:
            print("thất bại")
            continue
        target.write_text(strip_boilerplate(text), encoding="utf-8")
        print(f"{target.stat().st_size // 1024} KB")
        ok += 1
        time.sleep(args.delay)

    print(f"\nĐã tải {ok}/{len(BOOKS)}.")
    print("Giờ hãy sinh lại solutions.txt: python3 make_solutions.py")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
