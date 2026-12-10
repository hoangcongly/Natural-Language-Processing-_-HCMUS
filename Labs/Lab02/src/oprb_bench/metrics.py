"""Evaluation metrics for OPRB (strictly faithful to the instructor notebook + plain-text normalization)."""

from __future__ import annotations

import html
import re
import unicodedata
from collections import Counter
from typing import Dict, List, Tuple

from jiwer import cer, wer

# Precompiled regexes for transparent, model-agnostic markup stripping
_RE_CODE_FENCE = re.compile(r"```[a-zA-Z0-9_-]*\n?|```")
_RE_GROUNDING_TAGS = re.compile(
    r"<\|ref\|>.*?<\|/ref\|>|<\|det\|>.*?<\|/det\|>|<\|grounding\|>",
    flags=re.DOTALL,
)
# Only real HTML/MathML tags emitted by the models are removed: a known tag name, optional
# name="value" attributes, then ">". The old pattern "<[^>]+>" also deleted ordinary text
# between any "<" and the next ">" (e.g. "x < y ... a > b" in math papers), which wiped whole
# paragraphs from predictions and GT alike.
_HTML_TAG_NAMES = (
    "table|thead|tbody|tfoot|tr|td|th|caption|colgroup|col|div|span|p|br|hr|img|figure|figcaption|"
    "sup|sub|b|i|u|s|em|strong|del|ins|mark|small|code|pre|center|ul|ol|li|h[1-6]|"
    "math|mi|mo|mn|ms|mtext|mrow|msub|msup|msubsup|mfrac|msqrt|mroot|mspace|mover|munder|"
    "munderover|mtable|mtr|mtd|mstyle|semantics|annotation"
)
_RE_HTML_TAG = re.compile(
    r"</?(?:" + _HTML_TAG_NAMES + r")"
    r"(?:\s+[A-Za-z_:][-A-Za-z0-9_:.]*\s*=\s*(?:\"[^\"<>]*\"|'[^'<>]*'|[^\s\"'<>]+))*"
    r"\s*/?>",
    flags=re.IGNORECASE,
)
_RE_MD_IMAGE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
_RE_MD_LINK = re.compile(r"\[([^\]]+)\]\([^)]*\)")
_RE_MD_HEADING = re.compile(r"(?m)^\s{0,3}#{1,6}\s+")
_RE_MD_BLOCKQUOTE = re.compile(r"(?m)^\s*>\s?")
_RE_MD_TABLE_SEP = re.compile(r"(?m)^\s*\|?(?:\s*:?-{3,}:?\s*\|)+\s*:?-{3,}:?\s*\|?\s*$")
_RE_MD_EMPHASIS = re.compile(r"(\*\*|__|\*|_|~~|`)+")
# "(cid:N)" = glyphs the PDF extractor could not map to Unicode. They are not visible on the
# page (1.66% of OPRB test GT tokens, 66% of pages), so no model can produce them.
_RE_PDF_CID = re.compile(r"\(cid:\d+\)")
_RE_LATEX_DELIM = re.compile(r"\$\$|\$|\\\[|\\\]|\\\(|\\\)")
_RE_TABLE_PIPE = re.compile(r"\|")
_RE_WS = re.compile(r"\s+")


# OPRB test GT rows have 10 tab-separated columns (verified on all 9,000 test files):
#   token, x0, y0, x1, y1, R, G, B, font, label
# The reference notebook required >= 11 columns, which silently drops EVERY row of the OPRB
# test GT (empty transcript -> every page fails). We keep its token logic but accept 10.
_GT_MIN_FIELDS = 10


def read_gt_tokens(gt_path: str) -> List[str]:
    """Read OPRB/DocBank GT tokens from field 0 (reference-notebook logic, 10-column rows)."""
    tokens: List[str] = []
    with open(gt_path, "r", encoding="utf-8-sig", errors="replace") as file:
        for line in file:
            fields = line.rstrip("\r\n").split("\t")
            if len(fields) >= _GT_MIN_FIELDS and fields[0].strip():
                tokens.append(fields[0].strip())
    return tokens


def read_gt_records(gt_path: str) -> List[Dict[str, str]]:
    """Read OPRB/DocBank GT token, font, and semantic category for Dataset Statistics."""
    records: List[Dict[str, str]] = []
    with open(gt_path, "r", encoding="utf-8-sig", errors="replace") as file:
        for line in file:
            fields = line.rstrip("\r\n").split("\t")
            if len(fields) >= _GT_MIN_FIELDS and fields[0].strip():
                records.append(
                    {
                        "token": fields[0].strip(),
                        # font / label are always the last two columns
                        "font": fields[-2].strip(),
                        "category": fields[-1].strip(),
                    }
                )
    return records


def clean_text(text: str, normalize_case: bool = True) -> str:
    """Exact text normalization from the instructor reference notebook."""
    if text is None:
        return ""
    text = unicodedata.normalize("NFKC", str(text))
    text = _RE_WS.sub(" ", text).strip()
    return text.casefold() if normalize_case else text


# DocBank/pdfminer layout placeholders (vector lines, figure objects) that sit in the GT
# token column but are not text: "##LTLine##", "##LTFigure##". Removed from GT in the plain track.
_RE_LT_PLACEHOLDER = re.compile(r"##LT[A-Za-z]+##")


def strip_markup(text: str) -> str:
    """Strip Markdown/HTML/grounding syntax while preserving readable document text.

    Used ONLY for the secondary plain-text normalized evaluation track so that
    OCR-VLMs emitting Markdown/HTML tables (e.g., PaddleOCR-VL-1.6, DeepSeek-OCR-2)
    can be evaluated both raw (strict instructor track) and markup-stripped
    (fair content-recognition track) using the exact same function for every model.
    It also drops the non-text DocBank placeholders ##LTLine## / ##LTFigure## and
    PDF "(cid:N)" glyph codes, which no model can (or should) transcribe.
    """
    if not text:
        return ""
    s = str(text)
    s = _RE_LT_PLACEHOLDER.sub(" ", s)
    s = _RE_PDF_CID.sub(" ", s)
    s = _RE_GROUNDING_TAGS.sub(" ", s)
    s = _RE_CODE_FENCE.sub(" ", s)
    s = _RE_MD_IMAGE.sub(" ", s)
    s = _RE_MD_LINK.sub(r"\1", s)
    s = _RE_MD_TABLE_SEP.sub(" ", s)
    s = _RE_HTML_TAG.sub(" ", s)
    s = html.unescape(s)
    s = _RE_MD_HEADING.sub("", s)
    s = _RE_MD_BLOCKQUOTE.sub("", s)
    s = _RE_TABLE_PIPE.sub(" ", s)
    s = _RE_LATEX_DELIM.sub(" ", s)
    s = _RE_MD_EMPHASIS.sub("", s)
    return _RE_WS.sub(" ", s).strip()


def bag_of_words_prf(reference: str, prediction: str) -> Tuple[float, float, float]:
    """Order-insensitive multiset bag-of-words token Precision, Recall, F1."""
    ref = Counter(reference.split())
    hyp = Counter(prediction.split())
    matched = sum((ref & hyp).values())
    ref_n, hyp_n = sum(ref.values()), sum(hyp.values())
    precision = matched / hyp_n if hyp_n else (1.0 if ref_n == 0 else 0.0)
    recall = matched / ref_n if ref_n else (1.0 if hyp_n == 0 else 0.0)
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
    return precision, recall, f1


def compute_metrics(
    ground_truth: str,
    prediction: str,
    normalize_case: bool = True,
) -> Dict[str, float | int]:
    """Exact primary metrics matching the instructor notebook."""
    ref = clean_text(ground_truth, normalize_case=normalize_case)
    hyp = clean_text(prediction, normalize_case=normalize_case)
    if not ref:
        raise ValueError("Empty GT transcript; cannot compute meaningful CER/WER.")
    p, r, f1 = bag_of_words_prf(ref, hyp)
    return {
        "cer": float(cer(ref, hyp)),
        "wer": float(wer(ref, hyp)),
        "token_precision": float(p),
        "token_recall": float(r),
        "token_f1": float(f1),
        "gt_words": len(ref.split()),
        "pred_words": len(hyp.split()),
        "gt_chars": len(ref),
        "pred_chars": len(hyp),
    }


def compute_dual_metrics(
    ground_truth: str,
    prediction: str,
    normalize_case: bool = True,
) -> Dict[str, float | int]:
    """Compute both strict raw metrics and markup-stripped plain-text metrics."""
    raw = compute_metrics(ground_truth, prediction, normalize_case=normalize_case)
    plain_gt = strip_markup(ground_truth)
    out = dict(raw)
    if not clean_text(plain_gt, normalize_case=normalize_case):
        # GT has no text once the ##LTFigure##/##LTLine## placeholders are dropped (a page that
        # is only a figure): the plain track is undefined, so it is left out of plain averages.
        out.update({k: None for k in (
            "plain_cer", "plain_wer", "plain_token_precision", "plain_token_recall",
            "plain_token_f1", "plain_pred_words")})
        return out
    plain = compute_metrics(
        plain_gt,
        strip_markup(prediction),
        normalize_case=normalize_case,
    )
    out.update(
        {
            "plain_cer": plain["cer"],
            "plain_wer": plain["wer"],
            "plain_token_precision": plain["token_precision"],
            "plain_token_recall": plain["token_recall"],
            "plain_token_f1": plain["token_f1"],
            "plain_pred_words": plain["pred_words"],
        }
    )
    return out
