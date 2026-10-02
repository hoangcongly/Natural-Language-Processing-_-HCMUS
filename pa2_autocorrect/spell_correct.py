"""Ghép language model + edit model thành bộ sửa lỗi — CHO SẴN, không cần sửa.

Thuật toán (noisy channel, video [2-2]/2):

    Với mỗi vị trí i trong câu, với mỗi candidate c của từ words[i]:
        score = log P(c | words[i])          <- edit model
              + LM.score(câu đã thay words[i] bằng c)   <- language model
    Chọn câu có score cao nhất.

Đề đảm bảo mỗi câu test có ĐÚNG MỘT lỗi.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from edit_model import EditModel
from holbrook import HolbrookCorpus, Sentence
from language_model import LanguageModel


@dataclass
class CorrectionResult:
    sentence: Sentence
    proposed: list[str]
    correct: list[str]

    @property
    def is_correct(self) -> bool:
        return self.proposed == self.correct

    def __str__(self) -> str:
        return (
            f"error   : {' '.join(self.sentence.get_error_sentence()[1:-1])}\n"
            f"proposed: {' '.join(self.proposed[1:-1])}\n"
            f"gold    : {' '.join(self.correct[1:-1])}"
        )


class SpellCorrect:
    def __init__(self, lm: LanguageModel, edit_model: EditModel):
        self.lm = lm
        self.edit_model = edit_model

    def correct_sentence(self, words: list[str]) -> list[str]:
        """Trả về câu đã sửa (giữ nguyên <s> / </s> ở hai đầu)."""
        best = list(words)
        best_score = self.lm.score(words) + math.log(0.9)

        for i in range(1, len(words) - 1):          # bỏ qua <s> và </s>
            original = words[i]
            for candidate, prob in self.edit_model.candidate_edits(original):
                if candidate == original or prob <= 0:
                    continue
                trial = list(words)
                trial[i] = candidate
                score = self.lm.score(trial) + math.log(prob)
                if score > best_score:
                    best_score, best = score, trial
        return best

    def evaluate(self, corpus: HolbrookCorpus) -> tuple[float, list[CorrectionResult]]:
        """Accuracy = số câu sửa đúng hoàn toàn / tổng số câu test."""
        results: list[CorrectionResult] = []
        for sentence in corpus.generate_test_cases():
            proposed = self.correct_sentence(sentence.get_error_sentence())
            results.append(
                CorrectionResult(sentence, proposed, sentence.get_correct_sentence())
            )
        if not results:
            return 0.0, results
        acc = sum(r.is_correct for r in results) / len(results)
        return acc, results
