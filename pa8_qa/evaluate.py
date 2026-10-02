#!/usr/bin/env python3
"""Harness chấm điểm PA8 — cả 2 phần, theo đúng thang điểm +1/-1/0 của đề.

    python3 evaluate.py              # chạy cả 2 phần
    python3 evaluate.py --part 1     # chỉ Wikipedia
    python3 evaluate.py --part 2     # chỉ Google
    python3 evaluate.py --verbose    # in từng đáp án
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from common.experiment import ExperimentLog  # noqa: E402
from googling import Googling, load_landmarks  # noqa: E402
from wiki import NO_ANSWER, WikiQA, format_jeopardy, load_gold, load_wives  # noqa: E402

DATA = Path(__file__).resolve().parent / "data"


def normalize(s: str) -> str:
    return " ".join(s.lower().replace(".", "").split())


def score_part1(verbose: bool) -> tuple[int, int, list[str]]:
    wives = load_wives(DATA / "wives.txt")
    gold = load_gold(DATA / "gold.txt")
    qa = WikiQA()
    total, max_score = 0, 0
    errors: list[str] = []

    for use_infobox in (True, False):
        label = "Infobox" if use_infobox else "Text patterns"
        print(f"\n--- Phần 1: {label} (use_infobox={use_infobox}) ---")
        try:
            answers = qa.process_file(DATA / "small-wiki.xml", wives, use_infobox)
        except NotImplementedError as e:
            print(f"  ⬜ chưa cài: {e}")
            return 0, 0, errors

        score = 0
        for wife in wives:
            guess = answers.get(wife, NO_ANSWER)
            valid = {normalize(a) for a in gold.get(wife, [])}
            if guess == NO_ANSWER or not guess:
                mark, pts = "○ No Answer", 0
            elif normalize(guess) in valid:
                mark, pts = "✅ đúng", 1
            else:
                mark, pts = "❌ SAI", -1
                errors.append(f"[{label}] {wife}: đoán '{guess}', cần {gold.get(wife)}")
            score += pts
            if verbose:
                print(f"  {mark:<12} {wife:<18} -> {format_jeopardy(guess)}")
        print(f"  điểm: {score:+d} / {len(wives)}")
        total += score
        max_score += len(wives)

    return total, max_score, errors


def score_part2(verbose: bool) -> tuple[int, int, list[str]]:
    landmarks = load_landmarks(DATA / "landmarks.txt")
    g = Googling()
    queries = g.process_queries(DATA / "googleResults_tagged.txt")
    print(f"\n--- Phần 2: Google snippets ({len(queries)} truy vấn) ---")

    score, max_score = 0, 0
    errors: list[str] = []
    correct, no_guess, wrong = [], [], []

    for name, results in queries.items():
        cities, countries = landmarks.get(name, ([], []))
        max_score += 2
        try:
            loc = g.guess_location(results)
        except NotImplementedError as e:
            print(f"  ⬜ chưa cài: {e}")
            return 0, 0, errors

        for guess, valid, field in ((loc.city, cities, "city"), (loc.country, countries, "country")):
            if not guess:
                score += 0
            elif normalize(guess) in valid:
                score += 1
            else:
                score -= 1
                errors.append(f"{name} [{field}]: đoán '{guess}', cần {valid}")

        both_ok = normalize(loc.city) in cities and normalize(loc.country) in countries
        if both_ok:
            correct.append(name)
        elif not loc.is_guess:
            no_guess.append(name)
        else:
            wrong.append(name)

        if verbose:
            print(f"  {name:<26} -> city='{loc.city}' country='{loc.country}'"
                  f"   (cần {cities} / {countries})")

    print(f"\n  CORRECT GUESSES  ({len(correct)}): {', '.join(correct) or '—'}")
    print(f"  NO GUESSES       ({len(no_guess)}): {', '.join(no_guess) or '—'}")
    print(f"  INCORRECT GUESSES({len(wrong)}): {', '.join(wrong) or '—'}")
    print(f"  điểm: {score:+d} / {max_score}")
    return score, max_score, errors


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", type=int, choices=[1, 2])
    ap.add_argument("--verbose", "-v", action="store_true")
    ap.add_argument("--errors", action="store_true")
    args = ap.parse_args()

    for f in ("small-wiki.xml", "wives.txt", "gold.txt", "landmarks.txt",
              "googleResults_tagged.txt"):
        if not (DATA / f).exists():
            print(f"[THIẾU DATA] {DATA / f}\nXem data/README.md.")
            return 2

    all_errors: list[str] = []
    s1 = m1 = s2 = m2 = 0
    if args.part in (None, 1):
        s1, m1, e1 = score_part1(args.verbose)
        all_errors += e1
    if args.part in (None, 2):
        s2, m2, e2 = score_part2(args.verbose)
        all_errors += e2

    print("\n" + "=" * 62)
    if m1:
        print(f"  Phần 1 (Wikipedia, 13đ) : {s1:+3d} / {m1}")
    if m2:
        print(f"  Phần 2 (Google, 11đ)    : {s2:+3d} / {m2}")
    print(f"  TỔNG                    : {s1 + s2:+3d} / {m1 + m2}")
    print("\n  Nhắc: đúng +1, SAI -1, No Answer 0.")
    print("  => Trả 'No Answer' khi không chắc luôn tốt hơn đoán liều.")
    print("=" * 62)

    if args.errors and all_errors:
        log = ExperimentLog("pa8_qa")
        log.record("run", part1=s1, part2=s2, total=s1 + s2)
        log.dump_errors(all_errors)

    return 0 if (s1 + s2) > 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
