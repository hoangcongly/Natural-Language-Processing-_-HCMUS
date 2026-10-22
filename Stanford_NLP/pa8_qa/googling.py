#!/usr/bin/env python3
"""PA8 Phần 2 — Question Answering với Google snippet (11 điểm).

    Bài giảng: [8-2]/3 Passage Retrieval and Answer Extraction

NHIỆM VỤ: trả lời "Where is the location of X?" với X là một công trình /
địa danh nổi tiếng, bằng cách trích câu trả lời từ Google snippet.

Trả về một Location(city, country) — trong đó `country` là TÊN BANG nếu
địa danh nằm ở Mỹ.

⚠️ CÁCH TÍNH ĐIỂM GIỐNG PHẦN 1: đúng +1, sai -1, không đoán 0.
   Tổng điểm nằm trong khoảng -20 đến +20 (10 địa danh × 2 trường).
   => Vẫn ưu tiên PRECISION.

Khác Phần 1 ở một điểm: đề CHO PHÉP dùng thông tin ngoài ở phần này
(ví dụ gazetteer danh sách thành phố/quốc gia) — bằng cách sửa
`process_queries()` hoặc thêm biến toàn cục.
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@dataclass
class Location:
    city: str = ""
    country: str = ""     # là TÊN BANG nếu ở Mỹ

    @property
    def is_guess(self) -> bool:
        return bool(self.city or self.country)


@dataclass
class GoogleQuery:
    """Một kết quả Google. Ba trường đúng như bản Java gốc."""

    title: str
    snip: str
    link: str


class Googling:
    def guess_location(self, results: list[GoogleQuery]) -> Location:
        """Đoán vị trí của một địa danh từ 10 kết quả Google của nó.

        Args:
            results: list GoogleQuery cho MỘT truy vấn

        Returns:
            Location(city, country). Trả về Location() rỗng = "không đoán"
            (được 0 điểm, an toàn hơn đoán sai -1 điểm).

        ------------------------------------------------------------------
        DỮ LIỆU BẠN CÓ
        ------------------------------------------------------------------
        Text đã được chạy qua **Stanford NER tagger**, gắn 3 loại nhãn:

            <LOCATION>Paris</LOCATION>
            <ORGANIZATION>Louvre Museum</ORGANIZATION>
            <PERSON>Gustave Eiffel</PERSON>

        Đề nói rõ: nhãn "không được chỉnh sửa gì, nên không đảm bảo đúng,
        tuy nhiên bạn vẫn sẽ thấy chúng hữu ích."

        Một số cụm còn được đánh dấu `<em>` — đó là những từ Google **bôi
        đậm** trong kết quả, thường chính là phần khớp với truy vấn.

        ------------------------------------------------------------------
        CHIẾN LƯỢC ĐỀ XUẤT
        ------------------------------------------------------------------
        1. Trích mọi <LOCATION> từ cả title lẫn snippet của 10 kết quả.
        2. Đếm phiếu — địa danh xuất hiện ở NHIỀU kết quả thì đáng tin hơn.
           Đây chính là ý tưởng "redundancy" trong QA (video [8-2]/3, và
           cũng là một trụ cột của Watson).
        3. Phân tách city vs country/state:
             - Pattern "X, Y" rất mạnh: "Paris, France" / "Chicago, Illinois"
             - Dùng gazetteer danh sách bang Mỹ và tên nước
             - Nếu Y là bang Mỹ -> trường `country` chứa tên bang
        4. Đặt NGƯỠNG TIN CẬY. Nếu ứng viên hàng đầu chỉ xuất hiện 1 lần,
           trả về Location() rỗng thay vì đoán liều.

        ------------------------------------------------------------------
        Ví dụ về ngưỡng (rất đáng làm):

            if votes[best] < 2:
                return Location()      # 0 điểm, an toàn
        """
        # TODO: PA8 phần 2
        raise NotImplementedError("PA8 Phần 2: cài Googling.guess_location")

    # ------------------------------------------------------------------
    # Hạ tầng — bạn ĐƯỢC sửa method này (đề cho phép, để nạp gazetteer)
    # ------------------------------------------------------------------

    def process_queries(self, path: str | Path) -> dict[str, list[GoogleQuery]]:
        """Đọc googleResults_tagged.txt.

        Định dạng: mỗi kết quả là 3 dòng (title / snippet / link), các kết
        quả cách nhau bằng dòng trống, mỗi truy vấn bắt đầu bằng dòng
        `QUERY: <tên địa danh>`.
        """
        queries: dict[str, list[GoogleQuery]] = {}
        current: str | None = None
        buffer: list[str] = []

        def flush() -> None:
            if current and len(buffer) >= 3:
                queries.setdefault(current, []).append(
                    GoogleQuery(buffer[0], buffer[1], buffer[2])
                )
            buffer.clear()

        for raw in Path(path).read_text(encoding="utf-8", errors="ignore").splitlines():
            line = raw.rstrip()
            if line.startswith("QUERY:"):
                flush()
                current = line[len("QUERY:"):].strip()
                queries.setdefault(current, [])
            elif not line.strip():
                flush()
            else:
                buffer.append(line.strip())
        flush()
        return queries


# ==========================================================================
# Tiện ích — dùng thoải mái
# ==========================================================================

NER_RE = re.compile(r"<(LOCATION|ORGANIZATION|PERSON)>(.*?)</\1>", re.S)
EM_RE = re.compile(r"<em>(.*?)</em>", re.S)

# Gazetteer — đề CHO PHÉP dùng thông tin ngoài ở Phần 2.
US_STATES = {
    "alabama", "alaska", "arizona", "arkansas", "california", "colorado",
    "connecticut", "delaware", "florida", "georgia", "hawaii", "idaho",
    "illinois", "indiana", "iowa", "kansas", "kentucky", "louisiana", "maine",
    "maryland", "massachusetts", "michigan", "minnesota", "mississippi",
    "missouri", "montana", "nebraska", "nevada", "new hampshire", "new jersey",
    "new mexico", "new york", "north carolina", "north dakota", "ohio",
    "oklahoma", "oregon", "pennsylvania", "rhode island", "south carolina",
    "south dakota", "tennessee", "texas", "utah", "vermont", "virginia",
    "washington", "west virginia", "wisconsin", "wyoming",
}


def extract_entities(text: str, kind: str = "LOCATION") -> list[str]:
    """Lấy mọi thực thể đã được NER gắn nhãn `kind`."""
    return [strip_tags(v) for k, v in NER_RE.findall(text) if k == kind]


def extract_bolded(text: str) -> list[str]:
    """Lấy các cụm Google bôi đậm (<em>)."""
    return [strip_tags(v) for v in EM_RE.findall(text)]


def strip_tags(text: str) -> str:
    return re.sub(r"<[^>]+>", "", text).strip()


def load_landmarks(path: str | Path) -> dict[str, tuple[list[str], list[str]]]:
    """landmarks.txt: `số<TAB>tên<TAB>city1/city2, country_or_state`

    Nhiều đáp án hợp lệ được phân tách bằng dấu `/`.
    """
    out: dict[str, tuple[list[str], list[str]]] = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        parts = line.split("\t")
        if len(parts) < 3:
            continue
        name = parts[1].strip()
        answer = parts[2]
        city_part, _, country_part = answer.rpartition(",")
        if not city_part:
            city_part, country_part = answer, ""
        cities = [c.strip().lower() for c in city_part.split("/") if c.strip()]
        countries = [c.strip().lower() for c in country_part.split("/") if c.strip()]
        out[name] = (cities, countries)
    return out
