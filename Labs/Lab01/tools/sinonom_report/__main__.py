"""CLI: ``python -m sinonom_report <lệnh>`` (chạy trong thư mục ``Labs/Lab01/tools``)."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .config import LabPaths
from .pipeline import ReportPipeline


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="sinonom_report", description=__doc__)
    parser.add_argument("--lab-root", default=Path(__file__).resolve().parents[2],
                        help="Thư mục Labs/Lab01 (mặc định: suy ra từ vị trí package)")
    sub = parser.add_subparsers(dest="command", required=True)
    merge = sub.add_parser("merge", help="Gộp các lần Download All vào result/")
    merge.add_argument("sessions", nargs="+", type=Path, help="Các file .zip / thư mục theo thứ tự thời gian")
    sub.add_parser("validate", help="Kiểm tra bộ JSON trong result/")
    sub.add_parser("report", help="Kiểm tra + sinh hình + sinh bảng LaTeX")
    args = parser.parse_args(argv)

    pipeline = ReportPipeline(LabPaths.from_root(args.lab_root))
    if args.command == "merge":
        dataset = pipeline.merge(args.sessions)
        print(f"Đã gộp {len(dataset.images)} ảnh vào {pipeline.paths.result}")
        return 0

    dataset = pipeline.dataset()
    validator = pipeline.validate(dataset)
    for issue in validator.issues:
        print(f"[LỖI] {issue.image} | {issue.check}: {issue.message}")
    print(f"Kiểm tra: {sum(r.passed for r in validator.results)}/{len(validator.results)} mục đạt")
    if args.command == "report":
        for path in pipeline.figures(dataset) + pipeline.tables(dataset, validator):
            print("  ->", path.relative_to(pipeline.paths.root))
    return 0 if validator.all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
