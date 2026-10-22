"""Tiện ích đọc/ghi dữ liệu dùng chung."""

from __future__ import annotations

import os
import random
from pathlib import Path
from typing import Iterator, Sequence, TypeVar

T = TypeVar("T")


def read_text(path: str | Path) -> str:
    return Path(path).read_text(encoding="utf-8", errors="ignore")


def read_lines(path: str | Path, *, strip: bool = True) -> list[str]:
    lines = read_text(path).splitlines()
    return [ln.strip() for ln in lines] if strip else lines


def read_tsv(path: str | Path, *, skip_comments: bool = True) -> Iterator[list[str]]:
    """Đọc file TSV, bỏ dòng trống và dòng bắt đầu bằng '#' (format .gr của PA5)."""
    for line in read_lines(path):
        if not line or (skip_comments and line.startswith("#")):
            continue
        yield line.split("\t")


def iter_files(directory: str | Path, *, suffix: str = "") -> Iterator[Path]:
    """Duyệt file trong thư mục theo thứ tự tên, bỏ qua file ẩn (.DS_Store!)."""
    for path in sorted(Path(directory).iterdir()):
        if path.name.startswith("."):
            continue
        if path.is_file() and path.name.endswith(suffix):
            yield path


def ensure_data(path: str | Path, hint: str) -> Path:
    """Kiểm tra data tồn tại; nếu không thì báo lỗi kèm hướng dẫn lấy data.

    Toàn bộ starter data gốc của khóa 2012 đã biến mất cùng Coursera, nên
    mỗi PA cần một thông điệp rõ ràng chỉ chỗ tải thay thế.
    """
    p = Path(path)
    if not p.exists():
        raise SystemExit(
            f"\n[THIẾU DATA] Không tìm thấy: {p}\n\n{hint}\n"
            f"Xem thêm: {p.parent}/README.md\n"
        )
    return p


# --------------------------------------------------------------------------
# Chia fold cho cross-validation (PA3)
# --------------------------------------------------------------------------


def k_fold_splits(items: Sequence[T], k: int = 10, *, seed: int | None = None):
    """Sinh k cặp (train, test).

    Nếu `seed` được đặt thì xáo trộn trước — mặc định KHÔNG xáo, để khớp
    với cách PA3 gốc chia fold theo chỉ số (`i % 10`).
    """
    idx = list(range(len(items)))
    if seed is not None:
        random.Random(seed).shuffle(idx)
    for fold in range(k):
        test_idx = {i for n, i in enumerate(idx) if n % k == fold}
        train = [items[i] for i in idx if i not in test_idx]
        test = [items[i] for i in idx if i in test_idx]
        yield train, test


def project_root() -> Path:
    """Thư mục gốc repo — để đường dẫn data không phụ thuộc cwd."""
    return Path(__file__).resolve().parent.parent
