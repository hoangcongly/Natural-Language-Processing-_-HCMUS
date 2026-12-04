"""Sinh hình minh hoạ cho báo cáo."""
from __future__ import annotations

from pathlib import Path
from statistics import median

from PIL import Image

from .config import LabPaths
from .dataset import AnnotationDataset
from .evidence import (CASES, PAIRED_GLYPHS_08457, SUMMARY_OTHER, SUMMARY_STRIPS, EvidenceCase, OtherPanel,
                       SteleAnchor, SummaryStrip)
from .imaging import Canvas, FontBook, PdfSource, SteleImage
from .records import AnnotationRecord


class FigureFactory:
    """Tạo và lưu các hình: tổng quan từng mặt bia, minh chứng PDF↔bia, lưới ô chữ."""

    def __init__(self, paths: LabPaths, dataset: AnnotationDataset) -> None:
        self.paths = paths
        self.dataset = dataset
        self.fonts = FontBook(paths.cjk_font)
        self.canvas = Canvas(self.fonts)
        self._pdfs = {v: PdfSource(paths.pdf(v)) for v in (1, 2)}
        self._steles: dict[str, SteleImage] = {}
        self.out = paths.figures
        self.out.mkdir(parents=True, exist_ok=True)

    def stele(self, image: str) -> SteleImage:
        if image not in self._steles:
            self._steles[image] = SteleImage(self.paths.images / image)
        return self._steles[image]

    def _save(self, img: Image.Image, name: str, quality: int = 88) -> Path:
        path = self.out / name
        img.save(path, quality=quality)
        return path

    # ---- 1. Tổng quan từng mặt bia ----------------------------------------
    def overview(self, record: AnnotationRecord) -> Path:
        img = self.stele(record.image).overview(record, max_height=1500)
        return self._save(img, f"overview_{record.code}.jpg")

    # ---- 2. Minh chứng PDF ↔ văn bia ----------------------------------------
    @staticmethod
    def _split_by_column(record: AnnotationRecord, ids: list[int]) -> list[list[int]]:
        """Tách dãy box liên tiếp thành từng đoạn nằm cùng một cột (chữ viết đài sang cột mới)."""
        groups: list[list[int]] = [[ids[0]]]
        for prev, cur in zip(ids, ids[1:]):
            a, b = record.boxes[prev].bbox, record.boxes[cur].bbox
            same_column = min(a[2], b[2]) - max(a[0], b[0]) > 0.3 * min(a[2] - a[0], b[2] - b[0])
            if same_column and b[1] >= a[1]:
                groups[-1].append(cur)
            else:
                groups.append([cur])
        return groups

    @staticmethod
    def _anchor_ids(record: AnnotationRecord, anchor: SteleAnchor) -> list[int]:
        return list(anchor.ids) or record.find(anchor.text)

    def _stele_crops(self, case: EvidenceCase, height: int) -> Image.Image:
        """Các vùng bia ứng với chuỗi neo của một trường hợp, ghép ngang cùng chiều cao."""
        record = self.dataset.record(case.image)
        stele = self.stele(case.image)
        crops = []
        for anchor in case.stele:
            ids = self._anchor_ids(record, anchor)
            emphasize = [ids[i] for i in anchor.emphasize]
            for group in self._split_by_column(record, ids):
                crops.append(stele.highlight(record, group, pad=anchor.pad, emphasize=emphasize))
        return self.canvas.hstack(crops, gap=16, align_height=height)

    def evidence(self, case: EvidenceCase, stele_height: int = 560, pdf_width: int = 1000) -> Path:
        pdf_parts = [self._pdfs[c.volume].render(c.page_index, c.rect) for c in case.pdf]
        pdf_block = self.canvas.fit_width(self.canvas.vstack(pdf_parts, gap=12), pdf_width)
        pdf_panel = self.canvas.titled(pdf_block, "PDF nguồn")
        stele_panel = self.canvas.titled(self._stele_crops(case, stele_height), "Ảnh văn bia")
        if stele_panel.width <= 800:
            figure = self.canvas.hstack([pdf_panel, stele_panel], gap=40)
        else:
            figure = self.canvas.vstack([pdf_panel, stele_panel], gap=30)
        return self._save(figure, f"evidence_{case.key}.jpg")

    def summary_strip(self, strip: SummaryStrip, char_px: int = 150) -> Path:
        """Đoạn cột ở chỗ lệch cho bản tóm tắt 1 trang: mọi ảnh cùng cỡ chữ (``char_px``), các đoạn xếp từ trên xuống."""
        record = self.dataset.record(strip.image)
        stele = self.stele(strip.image)
        groups = [(self._anchor_ids(record, anchor), anchor) for anchor in strip.pieces]
        boxes = [record.boxes[i] for ids, _ in groups for i in ids]
        char_w, char_h = median(b.width for b in boxes), median(b.height for b in boxes)
        pieces = [stele.column_strip(record, ids, [ids[i] for i in anchor.emphasize], scale=char_px / char_h,
                                     half_width=0.75 * char_w, pad=0.4 * char_h)
                  for ids, anchor in groups]
        return self._save(self.canvas.vstack(pieces, gap=char_px // 2), f"summary_{strip.key}.jpg", quality=92)

    def summary_other(self, panel: OtherPanel) -> list[Path]:
        """Một chỗ lệch của ảnh Other cho bản tóm tắt: dòng PDF và vùng bia, chữ liên quan viền xanh dương."""
        record = self.dataset.record(panel.image)
        stele = self.stele(panel.image)
        pieces = [stele.marked_region(record, region, list(panel.emphasize)) for region in panel.regions]
        bia = self.canvas.hstack(pieces[::-1], gap=60)       # vùng đầu tiên nằm bên phải, như thứ tự cột trên bia
        pdf = self._pdfs[panel.pdf.volume].render_marked(panel.pdf.page_index, panel.pdf.rect, panel.pdf_marks)
        return [self._save(pdf, f"summary_{panel.key}_pdf.png"),
                self._save(bia, f"summary_{panel.key}_bia.jpg", quality=92)]

    # ---- 3. Lưới ô chữ ---------------------------------------------------
    def paired_glyphs(self) -> Path:
        record = self.dataset.record("08457.jpg")
        ids = [i for pair in PAIRED_GLYPHS_08457 for i in record.find(pair)]
        img = self.canvas.tiles(self.stele(record.image), record, ids, tile=140, per_row=8)
        return self._save(img, "tiles_08457_pairs.jpg")

    def damage_examples(self, per_level: int = 6) -> Path:
        rows = []
        for level in (1, 2, 3):
            picked: list[tuple[AnnotationRecord, int]] = []
            for record in self.dataset.records():
                for box in record.boxes.values():
                    if box.is_damaged and box.damage_level == level and not box.unknown:
                        picked.append((record, box.box_id))
            picked = picked[:: max(1, len(picked) // per_level)][:per_level]
            tiles = [self.canvas.tiles(self.stele(r.image), r, [b], tile=150, per_row=1,
                                       caption=lambda b, r=r: f"{r.code}#{b}") for r, b in picked]
            if tiles:
                rows.append(self.canvas.titled(self.canvas.hstack(tiles, gap=6), f"Mức {level}"))
        return self._save(self.canvas.vstack(rows, gap=20), "tiles_damage_levels.jpg")

    def flagged_examples(self, flag: str, name: str, limit: int = 16) -> Path:
        picked = []
        for record in self.dataset.records():
            for box in record.boxes.values():
                if getattr(box, flag):
                    picked.append((record, box.box_id))
        picked = picked[:limit]
        tiles = [self.canvas.tiles(self.stele(r.image), r, [b], tile=140, per_row=1,
                                   caption=lambda b, r=r: f"{r.code}#{b}") for r, b in picked]
        rows = [self.canvas.hstack(tiles[i:i + 8], gap=6) for i in range(0, len(tiles), 8)]
        return self._save(self.canvas.vstack(rows, gap=10), name)

    # ---- chạy tất cả ------------------------------------------------------
    def build_all(self) -> list[Path]:
        outputs = [self.overview(r) for r in self.dataset.records()]
        outputs += [self.evidence(case) for case in CASES]
        outputs += [self.summary_strip(strip) for strip in SUMMARY_STRIPS]
        outputs += [path for panel in SUMMARY_OTHER for path in self.summary_other(panel)]
        outputs.append(self.paired_glyphs())
        outputs.append(self.damage_examples())
        outputs.append(self.flagged_examples("suspicious", "tiles_suspicious.jpg", limit=24))
        outputs.append(self.flagged_examples("unknown", "tiles_unknown.jpg"))
        return outputs
