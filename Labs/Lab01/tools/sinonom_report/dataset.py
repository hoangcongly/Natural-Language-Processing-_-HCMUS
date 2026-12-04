"""Đọc, gộp và ghi bộ ba file JSON xuất từ công cụ (Download All)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Iterator

from .records import AnnotationRecord

FILES = ("text_annotations.json", "inscription_content.json", "source_mismatches.json")


class AnnotationDataset:
    """Bộ dữ liệu gán nhãn: bản ghi theo ảnh + nội dung đã kiểm tra theo ảnh.

    Mỗi ảnh chỉ thuộc một trong hai file text_annotations / source_mismatches
    (theo lần lưu mới nhất), còn inscription_content được gộp độc lập.
    """

    def __init__(self, annotations: list[dict], mismatches: list[dict], contents: list[dict]) -> None:
        self._annotations = {d["image"]: d for d in annotations}
        self._mismatches = {d["image"]: d for d in mismatches}
        self._contents = {d["image"]: d for d in contents}

    # ---- I/O -------------------------------------------------------------
    @classmethod
    def load(cls, folder: str | Path) -> "AnnotationDataset":
        folder = Path(folder)
        read = lambda name: json.loads((folder / name).read_text(encoding="utf-8"))
        return cls(read(FILES[0]), read(FILES[2]), read(FILES[1]))

    def save(self, folder: str | Path, image_order: list[str] | None = None) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        order = image_order or sorted(set(self._annotations) | set(self._mismatches) | set(self._contents))
        pick = lambda table: [table[i] for i in order if i in table]
        payloads = {
            "text_annotations.json": pick(self._annotations),
            "inscription_content.json": pick(self._contents),
            "source_mismatches.json": pick(self._mismatches),
        }
        for name, data in payloads.items():
            (folder / name).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    # ---- gộp nhiều lần Download All -----------------------------------------
    def merged_with(self, newer: "AnnotationDataset") -> "AnnotationDataset":
        """Gộp theo hướng dẫn: đưa vào cùng một mảng, ảnh trùng giữ bản mới nhất."""
        annotations = dict(self._annotations)
        mismatches = dict(self._mismatches)
        contents = dict(self._contents)
        for image, doc in newer._annotations.items():
            annotations[image] = doc
            mismatches.pop(image, None)
        for image, doc in newer._mismatches.items():
            mismatches[image] = doc
            annotations.pop(image, None)
        contents.update(newer._contents)
        return AnnotationDataset(list(annotations.values()), list(mismatches.values()), list(contents.values()))

    # ---- truy vấn -----------------------------------------------------------
    @property
    def images(self) -> list[str]:
        return sorted(set(self._annotations) | set(self._mismatches))

    def record(self, image: str) -> AnnotationRecord:
        if image in self._annotations:
            return AnnotationRecord.from_json(self._annotations[image], mismatch=False)
        return AnnotationRecord.from_json(self._mismatches[image], mismatch=True)

    def records(self) -> Iterator[AnnotationRecord]:
        for image in self.images:
            yield self.record(image)

    def content(self, image: str) -> dict[str, str | None]:
        return self._contents[image]["content"]

    def original_text(self, image: str) -> str:
        return self.content(image)["Nguyên văn chữ Hán Nôm"] or ""

    def raw_mismatch(self, image: str) -> dict | None:
        return self._mismatches.get(image)

    def has_content(self, image: str) -> bool:
        return image in self._contents

    def is_normal(self, image: str) -> bool:
        return image in self._annotations
