"""Maximum Entropy (logistic regression) classifier — HẠ TẦNG, không cần sửa.

Bản gốc của đề viết bằng Java. Đây là bản Python tương đương: MaxEnt nhị phân
huấn luyện bằng SGD với L2 regularization.

    P(y|x) = exp(w · f(x,y)) / Σ_y' exp(w · f(x,y'))

Feature ở dạng thưa (sparse): mỗi feature là một chuỗi, có mặt = 1.0, vắng
mặt = 0.0. Với mỗi tên feature, model học MỘT trọng số cho MỖI nhãn — đúng
như đề bài mô tả ("hệ thống sẽ học hai trọng số riêng cho feature này").

Bài giảng: [4-1] Discriminative classifiers, [5-1] Advanced Maximum Entropy.
"""

from __future__ import annotations

import math
import random
from collections import defaultdict


class MaxEntClassifier:
    def __init__(self, labels: list[str], *, l2: float = 1e-4, lr: float = 0.1,
                 epochs: int = 12, seed: int = 0):
        self.labels = list(labels)
        self.l2 = l2
        self.lr = lr
        self.epochs = epochs
        self.rng = random.Random(seed)
        # weights[label][feature_name] -> float
        self.weights: dict[str, dict[str, float]] = {y: defaultdict(float) for y in self.labels}

    # -- suy luận ----------------------------------------------------------

    def scores(self, features: list[str]) -> dict[str, float]:
        return {
            y: sum(self.weights[y][f] for f in features) for y in self.labels
        }

    def probabilities(self, features: list[str]) -> dict[str, float]:
        s = self.scores(features)
        m = max(s.values())
        exps = {y: math.exp(v - m) for y, v in s.items()}
        z = sum(exps.values())
        return {y: v / z for y, v in exps.items()}

    def classify(self, features: list[str]) -> str:
        return max(self.scores(features).items(), key=lambda kv: kv[1])[0]

    # -- huấn luyện --------------------------------------------------------

    def train(self, examples: list[tuple[list[str], str]], *, verbose: bool = True) -> None:
        """examples: list các cặp (danh sách tên feature, nhãn đúng)."""
        data = list(examples)
        for epoch in range(self.epochs):
            self.rng.shuffle(data)
            loss = 0.0
            for features, gold in data:
                probs = self.probabilities(features)
                loss -= math.log(max(probs[gold], 1e-12))
                for y in self.labels:
                    # gradient của log-likelihood: (1[y=gold] - P(y|x)) * f
                    g = (1.0 if y == gold else 0.0) - probs[y]
                    wy = self.weights[y]
                    for f in features:
                        wy[f] += self.lr * (g - self.l2 * wy[f])
            if verbose:
                print(f"    epoch {epoch + 1:2d}/{self.epochs}  loss={loss / max(len(data),1):.4f}")
