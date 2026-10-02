"""Tokenizer và sentence segmenter dùng chung.

Bạn xây file này ở TUẦN 1 (video [1-2] Basic Text Processing) rồi tái dùng
cho PA2, PA3, PA4, PA7, PA8. Đây là lý do nên làm khóa học theo đúng thứ tự.

Không dùng nltk — mục đích là tự cài đặt.
"""

from __future__ import annotations

import re
from typing import Iterable

# --------------------------------------------------------------------------
# Word tokenization — phiên bản rút gọn của Penn Treebank tokenizer
# Tham chiếu: video [1-2]/3 "Word Tokenization", J+M 3.9
# --------------------------------------------------------------------------

# Các từ rút gọn tiếng Anh cần tách: "don't" -> "do" + "n't"
_CONTRACTIONS = re.compile(
    r"\b(can)(not)\b"
    r"|\b(d)('ye)\b"
    r"|\b(gim)(me)\b"
    r"|\b(gon)(na)\b"
    r"|\b(got)(ta)\b"
    r"|\b(lem)(me)\b"
    r"|\b(wan)(na)\b",
    re.IGNORECASE,
)

_TOKEN_RE = re.compile(
    r"""
      \d+(?:[.,]\d+)*%?          # số: 1,234.56  hoặc 45%
    | [A-Za-z]+(?:'[A-Za-z]+)?   # từ, kèm dấu nháy bên trong (don't -> don't)
    | [^\w\s]                    # dấu câu đơn lẻ
    """,
    re.VERBOSE,
)

_CLITICS = re.compile(r"(?i)^(.*?)(n't|'s|'re|'ve|'ll|'d|'m)$")


def word_tokenize(text: str, *, split_clitics: bool = True) -> list[str]:
    """Tách text thành list token.

    >>> word_tokenize("Dr. Smith doesn't pay $12.50.")
    ['Dr', '.', 'Smith', 'does', "n't", 'pay', '$', '12.50', '.']
    """
    text = _CONTRACTIONS.sub(lambda m: " ".join(g for g in m.groups() if g), text)
    tokens: list[str] = []
    for tok in _TOKEN_RE.findall(text):
        if split_clitics:
            m = _CLITICS.match(tok)
            if m and m.group(1):
                tokens.extend([m.group(1), m.group(2)])
                continue
        tokens.append(tok)
    return tokens


def simple_tokenize(text: str) -> list[str]:
    """Tokenizer thô: chỉ tách theo khoảng trắng + hạ chữ thường.

    Dùng cho PA3/PA7 nơi đề bài giả định token đã được tách sẵn — giữ hàm
    này để kết quả của bạn so sánh được với con số tham chiếu trong đề.
    """
    return text.lower().split()


def normalize(token: str, *, lowercase: bool = True, strip_punct: bool = False) -> str:
    """Chuẩn hóa một token (video [1-2]/4 Word Normalization)."""
    if lowercase:
        token = token.lower()
    if strip_punct:
        token = re.sub(r"^\W+|\W+$", "", token)
    return token


# --------------------------------------------------------------------------
# Sentence segmentation — video [1-2]/5
# --------------------------------------------------------------------------

_ABBREVIATIONS = {
    "dr", "mr", "mrs", "ms", "prof", "st", "jr", "sr", "inc", "ltd", "co",
    "vs", "etc", "e.g", "i.e", "fig", "no", "vol", "approx", "dept", "univ",
    "jan", "feb", "mar", "apr", "jun", "jul", "aug", "sep", "sept", "oct",
    "nov", "dec",
}

_SENT_BOUNDARY = re.compile(r"([.!?]+)(\s+)(?=[\"'(\[]?[A-Z0-9])")


def sentence_split(text: str) -> list[str]:
    """Tách câu bằng luật (decision-list đơn giản).

    Không hoàn hảo — đó là điểm mấu chốt của bài giảng: sentence segmentation
    thực chất là một bài toán phân loại, không phải một regex.
    """
    text = " ".join(text.split())
    if not text:
        return []

    sentences: list[str] = []
    start = 0
    for m in _SENT_BOUNDARY.finditer(text):
        end = m.end(1)
        candidate = text[start:end].strip()
        last_word = candidate.rstrip(".!?").split()[-1] if candidate.split() else ""
        # Không ngắt câu nếu từ cuối là viết tắt, hoặc là một chữ cái đơn (tên viết tắt: "J. R. R.")
        if last_word.lower() in _ABBREVIATIONS or (len(last_word) == 1 and last_word.isalpha()):
            continue
        sentences.append(candidate)
        start = m.end()
    tail = text[start:].strip()
    if tail:
        sentences.append(tail)
    return sentences


# --------------------------------------------------------------------------
# Stop words
# --------------------------------------------------------------------------


def load_stopwords(path: str) -> set[str]:
    """Đọc file stop-word (một từ mỗi dòng) — dùng cho PA3."""
    with open(path, encoding="utf-8", errors="ignore") as f:
        return {line.strip().lower() for line in f if line.strip()}


def filter_stopwords(tokens: Iterable[str], stopwords: set[str]) -> list[str]:
    return [t for t in tokens if t.lower() not in stopwords]


if __name__ == "__main__":
    import doctest

    doctest.testmod(verbose=True)
