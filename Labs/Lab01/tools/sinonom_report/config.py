"""Cấu hình đường dẫn của Lab 01."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class LabPaths:
    """Tập hợp mọi đường dẫn mà pipeline cần, suy ra từ thư mục ``Labs/Lab01``."""

    root: Path

    @classmethod
    def from_root(cls, root: str | Path) -> "LabPaths":
        return cls(Path(root).resolve())

    # ---- dữ liệu đầu vào -------------------------------------------------
    @property
    def images(self) -> Path:
        return self.root / "data" / "images"

    @property
    def pdf_dir(self) -> Path:
        return self.root / "data" / "pdf_nguon"

    @property
    def source_json(self) -> Path:
        return self.root / "data" / "student_020.json"

    # ---- kết quả gán nhãn ------------------------------------------------
    @property
    def result(self) -> Path:
        """Kết quả cuối cùng (3 file JSON) dùng để nộp bài."""
        return self.root / "result"

    # ---- báo cáo ---------------------------------------------------------
    @property
    def report(self) -> Path:
        return self.root / "report"

    @property
    def figures(self) -> Path:
        return self.report / "figures"

    @property
    def generated(self) -> Path:
        """Bảng LaTeX sinh tự động (được ``\\input`` trong báo cáo)."""
        return self.report / "generated"

    @property
    def cjk_font(self) -> Path:
        """Font Nôm Na Tống dùng để in nhãn Hán Nôm lên hình."""
        return self.report / "fonts" / "NomNaTong.ttf"

    def pdf(self, volume: int) -> Path:
        names = {
            1: "Tap-1_Bia-Hau-the-ki-XVII_760-trang.pdf",
            2: "Tap-2_Bia-Hau-the-ki-XVIII_648-trang.pdf",
        }
        return self.pdf_dir / names[volume]
