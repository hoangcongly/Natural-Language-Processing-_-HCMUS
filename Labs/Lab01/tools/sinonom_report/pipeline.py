"""Điều phối: gộp phiên → kiểm tra → sinh hình → sinh bảng."""
from __future__ import annotations

import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory

from .config import LabPaths
from .dataset import AnnotationDataset
from .figures import FigureFactory
from .latex_export import LatexTableWriter
from .notes import IMAGE_NOTES
from .validation import DatasetValidator

ASSIGNED_IMAGES = [
    "08456.jpg", "08457.jpg", "11508.jpg", "11509.jpg", "12231.jpg",
    "12867.jpg", "12884.jpg", "12885.jpg", "12886.jpg",
]


class ReportPipeline:
    def __init__(self, paths: LabPaths) -> None:
        self.paths = paths

    @staticmethod
    def _load_any(source: Path) -> AnnotationDataset:
        """Đọc một lần Download All (file .zip hoặc thư mục đã giải nén)."""
        if source.suffix == ".zip":
            with TemporaryDirectory() as tmp, zipfile.ZipFile(source) as zf:
                zf.extractall(tmp)
                return AnnotationDataset.load(tmp)
        return AnnotationDataset.load(source)

    def merge(self, sessions: list[Path]) -> AnnotationDataset:
        """Gộp các phiên theo thứ tự thời gian (phiên sau ghi đè ảnh trùng)."""
        merged = self._load_any(sessions[0])
        for session in sessions[1:]:
            merged = merged.merged_with(self._load_any(session))
        merged.save(self.paths.result, image_order=ASSIGNED_IMAGES)
        return AnnotationDataset.load(self.paths.result)

    def dataset(self) -> AnnotationDataset:
        return AnnotationDataset.load(self.paths.result)

    def validate(self, dataset: AnnotationDataset) -> DatasetValidator:
        validator = DatasetValidator(dataset, self.paths.images, ASSIGNED_IMAGES)
        validator.run()
        return validator

    def figures(self, dataset: AnnotationDataset) -> list[Path]:
        return FigureFactory(self.paths, dataset).build_all()

    def tables(self, dataset: AnnotationDataset, validator: DatasetValidator) -> list[Path]:
        writer = LatexTableWriter(dataset, self.paths.source_json, self.paths.generated)
        return [writer.summary_table(), writer.compact_summary_table(IMAGE_NOTES), writer.content_edits_table(),
                writer.validation_table(validator), writer.original_texts(), writer.macros(validator)]
