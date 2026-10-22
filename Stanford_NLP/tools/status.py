#!/usr/bin/env python3
"""Bảng tiến độ 8 bài — đếm số TODO còn lại và trạng thái test.

    python3 tools/status.py
    make status
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PAS = [
    ("pa1_spamlord",    "Spamlord",    "Tuần 1", "FP=0 và FN=0"),
    ("pa2_autocorrect", "Autocorrect", "Tuần 2", "0.11/0.13/0.18/≥0.18"),
    ("pa3_sentiment",   "Sentiment",   "Tuần 3", "acc ≈ 0.81"),
    ("pa4_ner",         "NER",         "Tuần 4", "F1 tăng dần theo feature"),
    ("pa5_pcfg",        "PCFG",        "Tuần 5", "perplexity thấp, không ∞"),
    ("pa6_cky",         "CKY",         "Tuần 6", "miniTest khớp, F1 ≈ 0.75"),
    ("pa7_ir",          "IR",          "Tuần 7", "khớp solutions.txt 4/4"),
    ("pa8_qa",          "Jeopardy",    "Tuần 8", "điểm > 0, ưu tiên precision"),
]

# Hai loại "việc chưa làm":
#   - stub ném NotImplementedError  (PA2, PA3, PA6, PA7, PA8)
#   - dấu TODO trong code/grammar   (PA1 regex, PA4 feature, PA5 luật .gr)
STUB_RE = re.compile(r"raise NotImplementedError")
TODO_RE = re.compile(r"(?:#|\"\"\"|\s)TODO\b")


def count_todos(pa_dir: Path) -> int:
    """Đếm số việc còn lại. PA1/PA4/PA5 không dùng stub nên phải đếm dấu TODO."""
    n = 0
    for path in list(pa_dir.glob("*.py")) + list(pa_dir.glob("*.gr")):
        text = path.read_text(encoding="utf-8", errors="ignore")
        n += len(STUB_RE.findall(text)) + len(TODO_RE.findall(text))
    return n


def test_summary(pa_dir: Path) -> str:
    tests = pa_dir / "tests"
    if not tests.is_dir():
        return "—"
    try:
        out = subprocess.run(
            [sys.executable, "-m", "pytest", str(tests), "-q", "--no-header"],
            capture_output=True, text=True, cwd=ROOT, timeout=180,
        ).stdout
    except Exception:
        return "?"
    m = re.search(r"(\d+) passed", out)
    passed = int(m.group(1)) if m else 0
    m = re.search(r"(\d+) failed", out)
    failed = int(m.group(1)) if m else 0
    m = re.search(r"(\d+) (?:skipped|xfailed)", out)
    skipped = int(m.group(1)) if m else 0
    if failed:
        return f"❌ {passed}✓ {failed}✗"
    if skipped:
        return f"🟡 {passed}✓ {skipped}⬜"
    return f"✅ {passed}✓"


def main() -> int:
    print()
    print("  Stanford NLP — tiến độ")
    print("  " + "─" * 74)
    print(f"  {'':<4}{'Bài':<14}{'Tuần':<8}{'TODO':<7}{'Test':<14}{'Ngưỡng đạt'}")
    print("  " + "─" * 74)

    total_todo = 0
    for i, (dirname, name, week, target) in enumerate(PAS, 1):
        pa_dir = ROOT / dirname
        if not pa_dir.is_dir():
            continue
        todos = count_todos(pa_dir)
        total_todo += todos
        mark = "✅" if todos == 0 else "⬜"
        print(f"  {mark}  {name:<14}{week:<8}{todos:<7}{test_summary(pa_dir):<14}{target}")

    print("  " + "─" * 74)
    done = sum(1 for d, *_ in PAS if (ROOT / d).is_dir() and count_todos(ROOT / d) == 0)
    print(f"  Hoàn thành {done}/8 bài · còn {total_todo} chỗ TODO")
    print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
