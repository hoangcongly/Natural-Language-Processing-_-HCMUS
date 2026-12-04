"""Xử lý ảnh: ảnh văn bia, trang PDF nguồn và các hàm ghép hình."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from statistics import median

import pymupdf
from PIL import Image, ImageDraw, ImageFont

from .records import AnnotationRecord, BoundingBox

# Màu theo đúng quy ước của công cụ (Hình trạng thái trong tutorial)
COLOR_INTACT = (34, 197, 94)
COLOR_DAMAGED = (239, 68, 68)
COLOR_EXPERT = (250, 204, 21)
COLOR_FONT = (236, 72, 153)
COLOR_MISS = (148, 163, 184)
COLOR_SUSPICIOUS = (168, 85, 247)
COLOR_CROP = (255, 122, 26)
COLOR_HIGHLIGHT = (0, 174, 239)


class FontBook:
    """Quản lý font: Nôm Na Tống cho chữ Hán Nôm, font hệ thống cho chữ Latin."""

    def __init__(self, cjk_font: Path) -> None:
        self.cjk_font = cjk_font

    @lru_cache(maxsize=32)
    def cjk(self, size: int) -> ImageFont.FreeTypeFont:
        return ImageFont.truetype(str(self.cjk_font), size)

    @lru_cache(maxsize=32)
    def latin(self, size: int) -> ImageFont.FreeTypeFont:
        for candidate in ("/System/Library/Fonts/Supplemental/Arial.ttf",
                          "/Library/Fonts/Arial Unicode.ttf",
                          "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
            if Path(candidate).exists():
                return ImageFont.truetype(candidate, size)
        return ImageFont.load_default()


class SteleImage:
    """Ảnh thác bản một mặt bia, kèm các thao tác cắt và vẽ box."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.image = Image.open(path).convert("RGB")

    @property
    def size(self) -> tuple[int, int]:
        return self.image.size

    def crop(self, region: tuple[float, float, float, float]) -> Image.Image:
        x1, y1, x2, y2 = region
        w, h = self.size
        return self.image.crop((max(0, int(x1)), max(0, int(y1)), min(w, int(x2)), min(h, int(y2))))

    @staticmethod
    def box_color(box: BoundingBox, label: str) -> tuple[int, int, int]:
        if label == "MISS":
            return COLOR_MISS
        if box.unavailable_font:
            return COLOR_FONT
        if box.expert_prediction:
            return COLOR_EXPERT
        return COLOR_DAMAGED if box.is_damaged else COLOR_INTACT

    def overview(self, record: AnnotationRecord, max_height: int = 1600) -> Image.Image:
        """Toàn bộ mặt bia, box tô màu theo trạng thái, vùng crop viền cam."""
        scale = min(1.0, max_height / self.size[1])
        img = self.image.resize((int(self.size[0] * scale), int(self.size[1] * scale)), Image.LANCZOS)
        draw = ImageDraw.Draw(img)
        width = max(2, int(5 * scale * 3))
        for box in record.boxes.values():
            label = record.label(box.box_id)
            rect = [v * scale for v in box.bbox]
            draw.rectangle(rect, outline=self.box_color(box, label), width=width)
            if box.suspicious:
                pad = width + 1
                draw.rectangle([rect[0] - pad, rect[1] - pad, rect[2] + pad, rect[3] + pad],
                               outline=COLOR_SUSPICIOUS, width=max(1, width - 1))
        if record.crop:
            draw.rectangle([v * scale for v in record.crop], outline=COLOR_CROP, width=width + 2)
        return img

    def region_around(self, boxes: list[BoundingBox], pad: float) -> tuple[float, float, float, float]:
        return (min(b.bbox[0] for b in boxes) - pad, min(b.bbox[1] for b in boxes) - pad,
                max(b.bbox[2] for b in boxes) + pad, max(b.bbox[3] for b in boxes) + pad)

    def highlight(self, record: AnnotationRecord, box_ids: list[int], pad: float = 120,
                  emphasize: list[int] | None = None) -> Image.Image:
        """Cắt vùng quanh các box, vẽ toàn bộ box trong vùng; box cần nhấn mạnh viền xanh dương."""
        targets = [record.boxes[i] for i in box_ids]
        region = self.region_around(targets, pad)
        out = self.crop(region)
        draw = ImageDraw.Draw(out)
        ox, oy = max(0, int(region[0])), max(0, int(region[1]))
        emphasize = set(emphasize or [])
        for box in record.boxes.values():
            x1, y1, x2, y2 = box.bbox
            if x2 < region[0] or x1 > region[2] or y2 < region[1] or y1 > region[3]:
                continue
            color = COLOR_HIGHLIGHT if box.box_id in emphasize else self.box_color(box, record.label(box.box_id))
            draw.rectangle([x1 - ox, y1 - oy, x2 - ox, y2 - oy], outline=color,
                           width=6 if box.box_id in emphasize else 3)
        return out

    def column_strip(self, record: AnnotationRecord, box_ids: list[int], emphasize: list[int],
                     scale: float, half_width: float, pad: float) -> Image.Image:
        """Đoạn cột chứa các box liên tiếp: cắt sát theo cột, phóng theo ``scale``, chỉ vẽ box cần nhấn mạnh."""
        targets = [record.boxes[i] for i in box_ids]
        cx = median((b.bbox[0] + b.bbox[2]) / 2 for b in targets)
        region = (cx - half_width, min(b.bbox[1] for b in targets) - pad,
                  cx + half_width, max(b.bbox[3] for b in targets) + pad)
        out = self.crop(region)
        out = out.resize((round(out.width * scale), round(out.height * scale)), Image.LANCZOS)
        ox, oy = max(0, int(region[0])), max(0, int(region[1]))
        draw = ImageDraw.Draw(out)
        for i in emphasize:
            x1, y1, x2, y2 = record.boxes[i].bbox
            draw.rectangle([(x1 - ox) * scale, (y1 - oy) * scale, (x2 - ox) * scale, (y2 - oy) * scale],
                           outline=COLOR_HIGHLIGHT, width=7)
        return out

    def marked_region(self, record: AnnotationRecord, region: tuple[float, float, float, float],
                      emphasize: list[int], width: int = 8) -> Image.Image:
        """Một vùng ảnh ở độ phân giải gốc, chỉ vẽ các box cần nhấn mạnh nằm trong vùng."""
        out = self.crop(region)
        ox, oy = max(0, int(region[0])), max(0, int(region[1]))
        draw = ImageDraw.Draw(out)
        for i in emphasize:
            x1, y1, x2, y2 = record.boxes[i].bbox
            if x2 < region[0] or x1 > region[2] or y2 < region[1] or y1 > region[3]:
                continue
            draw.rectangle([x1 - ox, y1 - oy, x2 - ox, y2 - oy], outline=COLOR_HIGHLIGHT, width=width)
        return out


class PdfSource:
    """Trang PDF nguồn; chỉ render (không trích text vì PDF dùng font mã hoá)."""

    def __init__(self, path: Path) -> None:
        self.document = pymupdf.open(path)

    def render(self, page_index: int, rect: tuple[float, float, float, float], dpi: int = 240) -> Image.Image:
        pix = self.document[page_index].get_pixmap(dpi=dpi, clip=pymupdf.Rect(*rect))
        return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)

    def render_marked(self, page_index: int, rect: tuple[float, float, float, float],
                      marks: tuple[tuple[float, float, float, float], ...], dpi: int = 300) -> Image.Image:
        """Như ``render``, kèm khung xanh dương quanh các vùng ``marks`` (point, toạ độ trang)."""
        img = self.render(page_index, rect, dpi)
        k = dpi / 72
        draw = ImageDraw.Draw(img)
        for x1, y1, x2, y2 in marks:
            draw.rectangle([(x1 - rect[0]) * k, (y1 - rect[1]) * k, (x2 - rect[0]) * k, (y2 - rect[1]) * k],
                           outline=COLOR_HIGHLIGHT, width=4)
        return img


class Canvas:
    """Ghép nhiều ảnh con thành một hình có tiêu đề."""

    def __init__(self, fonts: FontBook) -> None:
        self.fonts = fonts

    @staticmethod
    def fit_height(img: Image.Image, height: int) -> Image.Image:
        return img.resize((max(1, int(img.width * height / img.height)), height), Image.LANCZOS)

    @staticmethod
    def fit_width(img: Image.Image, width: int) -> Image.Image:
        return img.resize((width, max(1, int(img.height * width / img.width))), Image.LANCZOS)

    def titled(self, img: Image.Image, title: str, size: int = 26) -> Image.Image:
        head = size + 18
        out = Image.new("RGB", (img.width, img.height + head), "white")
        ImageDraw.Draw(out).text((8, 6), title, fill=(30, 30, 30), font=self.fonts.latin(size))
        out.paste(img, (0, head))
        return out

    @staticmethod
    def hstack(images: list[Image.Image], gap: int = 24, align_height: int | None = None) -> Image.Image:
        if align_height:
            images = [Canvas.fit_height(i, align_height) for i in images]
        w = sum(i.width for i in images) + gap * (len(images) - 1)
        h = max(i.height for i in images)
        out = Image.new("RGB", (w, h), "white")
        x = 0
        for i in images:
            out.paste(i, (x, 0))
            x += i.width + gap
        return out

    @staticmethod
    def vstack(images: list[Image.Image], gap: int = 24) -> Image.Image:
        w = max(i.width for i in images)
        h = sum(i.height for i in images) + gap * (len(images) - 1)
        out = Image.new("RGB", (w, h), "white")
        y = 0
        for i in images:
            out.paste(i, (0, y))
            y += i.height + gap
        return out

    def tiles(self, stele: SteleImage, record: AnnotationRecord, box_ids: list[int],
              tile: int = 150, per_row: int = 8, caption=None) -> Image.Image:
        """Lưới ô chữ: ảnh cắt từng box + số thứ tự + nhãn Hán Nôm."""
        rows = (len(box_ids) + per_row - 1) // per_row
        cell_h = tile + 52
        out = Image.new("RGB", (per_row * (tile + 10) + 10, rows * (cell_h + 10) + 10), "white")
        draw = ImageDraw.Draw(out)
        for n, bid in enumerate(box_ids):
            box = record.boxes[bid]
            r, c = divmod(n, per_row)
            x, y = 10 + c * (tile + 10), 10 + r * (cell_h + 10)
            pad_w, pad_h = box.width * 0.08, box.height * 0.08
            piece = stele.crop((box.bbox[0] - pad_w, box.bbox[1] - pad_h, box.bbox[2] + pad_w, box.bbox[3] + pad_h))
            piece.thumbnail((tile, tile))
            out.paste(piece, (x + (tile - piece.width) // 2, y + (tile - piece.height) // 2))
            draw.rectangle([x - 2, y - 2, x + tile + 1, y + tile + 1],
                           outline=stele.box_color(box, record.label(bid)), width=3)
            text = caption(bid) if caption else f"#{bid}"
            draw.text((x + 2, y + tile + 6), text, fill=(20, 40, 160), font=self.fonts.latin(20))
            label = record.label(bid)
            draw.text((x + tile - 40, y + tile + 4), label if label != "MISS" else "∅",
                      fill=(0, 0, 0), font=self.fonts.cjk(38))
        return out
