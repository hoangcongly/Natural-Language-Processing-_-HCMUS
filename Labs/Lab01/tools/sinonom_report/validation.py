"""Kiểm tra tính nhất quán của bộ dữ liệu sau gán nhãn."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from PIL import Image

from .dataset import AnnotationDataset
from .records import AnnotationRecord
from .text import MISSING_TOKEN, HanNomText


@dataclass(frozen=True)
class ValidationIssue:
    image: str
    check: str
    message: str


@dataclass(frozen=True)
class CheckResult:
    image: str
    check: str
    passed: bool


class DatasetValidator:
    """Tập hợp các kiểm tra độc lập; mỗi kiểm tra trả về danh sách lỗi (rỗng = đạt)."""

    def __init__(self, dataset: AnnotationDataset, image_dir: Path, expected_images: list[str]) -> None:
        self.dataset = dataset
        self.image_dir = image_dir
        self.expected_images = expected_images
        self.results: list[CheckResult] = []
        self.issues: list[ValidationIssue] = []

    # ---- API ---------------------------------------------------------------
    def run(self) -> list[ValidationIssue]:
        self._record("*", "đủ ảnh được phân công", self._check_coverage())
        for record in self.dataset.records():
            size = Image.open(self.image_dir / record.image).size
            self._record(record.image, "ID box liên tục 1..n", self._check_ids(record))
            self._record(record.image, "bbox nằm trong ảnh", self._check_geometry(record, size))
            self._record(record.image, "cờ trạng thái hợp lệ", self._check_flags(record))
            self._record(record.image, "nhãn khớp nguyên văn", self._check_alignment(record))
        return self.issues

    @property
    def all_passed(self) -> bool:
        return not self.issues

    # ---- nội bộ ----------------------------------------------------------
    def _record(self, image: str, check: str, errors: list[str]) -> None:
        self.results.append(CheckResult(image, check, not errors))
        self.issues.extend(ValidationIssue(image, check, e) for e in errors)

    def _check_coverage(self) -> list[str]:
        errors = []
        saved = set(self.dataset.images)
        for image in self.expected_images:
            if image not in saved:
                errors.append(f"{image} chưa được Save Annotation")
            if not self.dataset.has_content(image):
                errors.append(f"{image} thiếu inscription_content")
        return errors

    @staticmethod
    def _check_ids(record: AnnotationRecord) -> list[str]:
        ids = record.ordered_ids()
        expected = list(range(1, len(ids) + 1))
        errors = [] if ids == expected else ["Box ID không liên tục"]
        if record.kind != "other" and set(record.annotations) != set(ids):
            errors.append("annotations không phủ đủ các box")
        return errors

    @staticmethod
    def _check_geometry(record: AnnotationRecord, size: tuple[int, int]) -> list[str]:
        w, h = size
        return [
            f"box {b.box_id} vượt khỏi ảnh hoặc suy biến"
            for b in record.boxes.values()
            if not (0 <= b.bbox[0] < b.bbox[2] <= w and 0 <= b.bbox[1] < b.bbox[3] <= h)
        ]

    @staticmethod
    def _check_flags(record: AnnotationRecord) -> list[str]:
        errors = []
        for b in record.boxes.values():
            label = record.label(b.box_id)
            if b.is_damaged and b.damage_level not in (1, 2, 3):
                errors.append(f"box {b.box_id} damaged nhưng chưa chọn mức")
            if not b.is_damaged and b.damage_level is not None:
                errors.append(f"box {b.box_id} intact nhưng có mức hư hại")
            if b.unknown and (not b.is_damaged or b.unavailable_font or b.expert_prediction or b.suspicious):
                errors.append(f"box {b.box_id} unknown không hợp lệ")
            if label == "□" and not b.unknown:
                errors.append(f"box {b.box_id} nhãn □ nhưng chưa bật Unknown")
            if label == "@" and not b.unavailable_font:
                errors.append(f"box {b.box_id} nhãn @ nhưng chưa bật Unavailable Font")
            if label != "□" and b.unknown:
                errors.append(f"box {b.box_id} bật Unknown nhưng nhãn là {label}")
            if label == MISSING_TOKEN and any((b.unknown, b.unavailable_font, b.expert_prediction, b.suspicious)):
                errors.append(f"box {b.box_id} MISS không được mang cờ")
        return errors

    def _check_alignment(self, record: AnnotationRecord) -> list[str]:
        source = HanNomText.characters(self.dataset.original_text(record.image))
        seq = record.sequence()
        if record.kind == "normal":
            return [] if seq == source else ["chuỗi nhãn khác nguyên văn"]
        if record.kind == "missing_text":
            kept = [t for t in seq if t != MISSING_TOKEN]
            miss = seq.count(MISSING_TOKEN)
            errors = [] if kept == source else ["chuỗi nhãn (bỏ MISS) khác nguyên văn"]
            if miss != len(record.boxes) - len(source):
                errors.append("số MISS không bằng chênh lệch số box")
            return errors
        if record.kind == "extra_text":
            if Counter(seq) + Counter(record.excluded) != Counter(source):
                return ["nhãn + ký tự loại trừ không đúng bằng nguyên văn"]
            if not self._is_subsequence(seq, source):
                return ["chuỗi nhãn không giữ đúng thứ tự nguyên văn"]
            return []
        return []

    @staticmethod
    def _is_subsequence(seq: list[str], source: list[str]) -> bool:
        it = iter(source)
        return all(any(ch == s for s in it) for ch in seq)
