"""Mô hình dữ liệu cho một bản ghi gán nhãn (một mặt bia)."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable

from .text import MISSING_TOKEN

FLAGS = ("unknown", "unavailable_font", "expert_prediction", "suspicious")


@dataclass
class BoundingBox:
    box_id: int
    bbox: tuple[float, float, float, float]
    status: str = "intact"
    damage_level: int | None = None
    unknown: bool = False
    unavailable_font: bool = False
    expert_prediction: bool = False
    suspicious: bool = False

    @classmethod
    def from_json(cls, box_id: str, data: dict) -> "BoundingBox":
        return cls(
            box_id=int(box_id),
            bbox=tuple(data["bbox"]),
            status=data.get("status", "intact"),
            damage_level=data.get("damage_level"),
            **{flag: bool(data.get(flag, False)) for flag in FLAGS},
        )

    @property
    def is_damaged(self) -> bool:
        return self.status == "damaged"

    @property
    def width(self) -> float:
        return self.bbox[2] - self.bbox[0]

    @property
    def height(self) -> float:
        return self.bbox[3] - self.bbox[1]


@dataclass
class AnnotationRecord:
    """Một ảnh văn bia sau khi Save Annotation.

    ``kind`` là ``normal`` (nằm trong text_annotations.json) hoặc một trong các
    loại chênh lệch ``extra_text`` / ``missing_text`` / ``other``
    (nằm trong source_mismatches.json).
    """

    image: str
    kind: str
    boxes: dict[int, BoundingBox]
    annotations: dict[int, str]
    raw: dict = field(repr=False)

    @classmethod
    def from_json(cls, data: dict, *, mismatch: bool) -> "AnnotationRecord":
        kind = data["issue_type"][0] if mismatch else "normal"
        boxes = {int(k): BoundingBox.from_json(k, v) for k, v in data["bounding_boxes"].items()}
        annotations = {int(k): v for k, v in data.get("annotations", {}).items()}
        return cls(data["image"], kind, boxes, annotations, data)

    # ---- truy vấn tiện lợi -------------------------------------------------
    @property
    def code(self) -> str:
        return self.image.rsplit(".", 1)[0]

    @property
    def is_mismatch(self) -> bool:
        return self.kind != "normal"

    @property
    def note(self) -> str:
        return self.raw.get("note", "")

    @property
    def excluded(self) -> list[str]:
        return list(self.raw.get("excluded_characters", []))

    @property
    def crop(self) -> tuple[float, float, float, float] | None:
        """Vùng crop quy đổi về toạ độ ảnh gốc (JSON lưu theo ảnh đã resize)."""
        crop = self.raw.get("crop")
        resize = self.raw.get("image_resize")
        if not crop or not resize:
            return None
        sx, sy = resize["scale_x"], resize["scale_y"]
        (x1, y1), (x2, y2) = crop["top_left"], crop["bottom_right"]
        return (x1 / sx, y1 / sy, x2 / sx, y2 / sy)

    def ordered_ids(self) -> list[int]:
        return sorted(self.boxes)

    def sequence(self) -> list[str]:
        """Chuỗi nhãn theo thứ tự đọc (Box ID 1..n)."""
        return [self.annotations[i] for i in self.ordered_ids()]

    def find(self, anchor: str, miss_symbol: str = "〇") -> list[int]:
        """Trả về Box ID của lần xuất hiện đầu tiên của ``anchor`` trong chuỗi nhãn."""
        tokens = [miss_symbol if t == MISSING_TOKEN else t for t in self.sequence()]
        text = "".join(tokens)
        pos = text.find(anchor)
        if pos < 0:
            raise KeyError(f"{self.image}: không tìm thấy 「{anchor}」 trong chuỗi nhãn")
        ids = self.ordered_ids()
        return ids[pos:pos + len(anchor)]

    def boxes_where(self, predicate) -> list[BoundingBox]:
        return [self.boxes[i] for i in self.ordered_ids() if predicate(self.boxes[i])]

    def label(self, box_id: int) -> str:
        return self.annotations.get(box_id, "")


@dataclass(frozen=True)
class RecordStatistics:
    image: str
    kind: str
    characters: int
    boxes: int
    intact: int
    damaged_by_level: tuple[int, int, int]
    unknown: int
    unavailable_font: int
    expert_prediction: int
    suspicious: int
    missing: int
    excluded: int

    @classmethod
    def of(cls, record: AnnotationRecord, character_count: int) -> "RecordStatistics":
        boxes: Iterable[BoundingBox] = record.boxes.values()
        boxes = list(boxes)
        levels = tuple(sum(1 for b in boxes if b.is_damaged and b.damage_level == lv) for lv in (1, 2, 3))
        return cls(
            image=record.image,
            kind=record.kind,
            characters=character_count,
            boxes=len(boxes),
            intact=sum(1 for b in boxes if not b.is_damaged),
            damaged_by_level=levels,
            unknown=sum(b.unknown for b in boxes),
            unavailable_font=sum(b.unavailable_font for b in boxes),
            expert_prediction=sum(b.expert_prediction for b in boxes),
            suspicious=sum(b.suspicious for b in boxes),
            missing=sum(1 for v in record.annotations.values() if v == MISSING_TOKEN),
            excluded=len(record.excluded),
        )
