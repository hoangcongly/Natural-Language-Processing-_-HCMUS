"""MEMM + Viterbi decoding — HẠ TẦNG, không cần sửa.

Maximum Entropy Markov Model: một MaxEnt classifier cục bộ tại mỗi vị trí,
điều kiện trên nhãn TRƯỚC ĐÓ, rồi giải mã toàn câu bằng Viterbi.

    P(y_1..y_n | x) = Π_i P(y_i | y_{i-1}, x)

Đây là lý do đề bài cho phép bạn nhìn MỌI từ trong câu (chúng đều được quan
sát) nhưng CHỈ nhãn ngay trước đó.

Bài giảng: [4-2]/4 Maximum Entropy Sequence Models.
"""

from __future__ import annotations

import math

from feature_factory import FeatureFactory
from maxent import MaxEntClassifier

START_LABEL = "O"


class MEMM:
    def __init__(self, labels: list[str], feature_factory: FeatureFactory, **kwargs):
        self.labels = list(labels)
        self.ff = feature_factory
        self.classifier = MaxEntClassifier(self.labels, **kwargs)

    def train(self, sentences: list[tuple[list[str], list[str]]], *, verbose: bool = True) -> None:
        """sentences: list các cặp (words, labels)."""
        examples: list[tuple[list[str], str]] = []
        for words, labels in sentences:
            previous = START_LABEL
            for i, gold in enumerate(labels):
                examples.append((self.ff.compute_features(words, previous, i), gold))
                previous = gold
        if verbose:
            print(f"    {len(examples)} training example, "
                  f"{len({f for fs, _ in examples for f in fs})} feature riêng biệt")
        self.classifier.train(examples, verbose=verbose)

    def decode(self, words: list[str]) -> list[str]:
        """Viterbi: tìm chuỗi nhãn có xác suất cao nhất cho cả câu."""
        n = len(words)
        if n == 0:
            return []

        # viterbi[i][y] = log-prob tốt nhất của tiền tố kết thúc ở nhãn y tại i
        viterbi: list[dict[str, float]] = [{} for _ in range(n)]
        backptr: list[dict[str, str]] = [{} for _ in range(n)]

        for y, p in self.classifier.probabilities(
            self.ff.compute_features(words, START_LABEL, 0)
        ).items():
            viterbi[0][y] = math.log(max(p, 1e-12))
            backptr[0][y] = START_LABEL

        for i in range(1, n):
            for prev in self.labels:
                if prev not in viterbi[i - 1]:
                    continue
                probs = self.classifier.probabilities(
                    self.ff.compute_features(words, prev, i)
                )
                base = viterbi[i - 1][prev]
                for y, p in probs.items():
                    score = base + math.log(max(p, 1e-12))
                    if y not in viterbi[i] or score > viterbi[i][y]:
                        viterbi[i][y] = score
                        backptr[i][y] = prev

        best = max(viterbi[n - 1].items(), key=lambda kv: kv[1])[0]
        out = [best]
        for i in range(n - 1, 0, -1):
            best = backptr[i][best]
            out.append(best)
        return list(reversed(out))

    def greedy_decode(self, words: list[str]) -> list[str]:
        """Giải mã tham lam — để so sánh với Viterbi trong error analysis."""
        out, previous = [], START_LABEL
        for i in range(len(words)):
            y = self.classifier.classify(self.ff.compute_features(words, previous, i))
            out.append(y)
            previous = y
        return out
