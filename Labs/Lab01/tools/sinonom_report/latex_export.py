"""Xuất bảng LaTeX (booktabs) từ bộ dữ liệu để báo cáo luôn khớp với JSON nộp bài."""
from __future__ import annotations

import json
from pathlib import Path

from .dataset import AnnotationDataset
from .records import RecordStatistics
from .text import HanNomText, TextDiffer
from .validation import DatasetValidator

KIND_LABEL = {
    "normal": "Khớp",
    "extra_text": "Extra",
    "missing_text": "Missing",
    "other": "Other",
}


_LATEX_SPECIAL = {"\\": r"\textbackslash{}", "{": r"\{", "}": r"\}", "&": r"\&",
                  "%": r"\%", "#": r"\#", "_": r"\_", "$": r"\$", "^": r"\^{}", "~": r"\~{}"}


def _cjk(text: str) -> str:
    """Escape ký tự đặc biệt của LaTeX (văn bản có thể chứa ``{虫+買}``, ``[為]``...)."""
    return "".join(_LATEX_SPECIAL.get(ch, ch) for ch in text)


class LatexTableWriter:
    """Mỗi phương thức ghi một file ``.tex`` chứa một bảng hoàn chỉnh."""

    def __init__(self, dataset: AnnotationDataset, source_json: Path, out_dir: Path) -> None:
        self.dataset = dataset
        self.source = json.loads(source_json.read_text(encoding="utf-8"))
        self.out = out_dir
        self.out.mkdir(parents=True, exist_ok=True)

    def _write(self, name: str, body: str) -> Path:
        path = self.out / name
        path.write_text(body, encoding="utf-8")
        return path

    def source_text(self, image: str) -> str:
        code = str(int(image.split(".")[0]))
        for record in self.source:
            for face in record["noi_dung"]:
                if face["ky_hieu"] == code:
                    return next(s["van_ban"] for s in face["chuyen_muc"] if s["tieu_de"] == "Nguyên văn chữ Hán Nôm")
        raise KeyError(image)

    # ---- Bảng thống kê -----------------------------------------------------
    def statistics(self) -> list[RecordStatistics]:
        return [RecordStatistics.of(r, len(HanNomText.characters(self.dataset.original_text(r.image))))
                for r in self.dataset.records()]

    def summary_table(self) -> Path:
        stats = self.statistics()
        rows = []
        for s in stats:
            d1, d2, d3 = s.damaged_by_level
            rows.append(f"{s.image.split('.')[0]} & {KIND_LABEL[s.kind]} & {s.characters} & {s.boxes} & "
                        f"{s.intact} & {d1} & {d2} & {d3} & {s.unknown} & {s.expert_prediction} & "
                        f"{s.unavailable_font} & {s.suspicious} & {s.missing} & {s.excluded} \\\\")
        tot = lambda f: sum(f(s) for s in stats)
        rows.append(r"\midrule")
        rows.append(f"\\textbf{{Tổng}} & & {tot(lambda s: s.characters)} & {tot(lambda s: s.boxes)} & "
                    f"{tot(lambda s: s.intact)} & {tot(lambda s: s.damaged_by_level[0])} & "
                    f"{tot(lambda s: s.damaged_by_level[1])} & {tot(lambda s: s.damaged_by_level[2])} & "
                    f"{tot(lambda s: s.unknown)} & {tot(lambda s: s.expert_prediction)} & "
                    f"{tot(lambda s: s.unavailable_font)} & {tot(lambda s: s.suspicious)} & "
                    f"{tot(lambda s: s.missing)} & {tot(lambda s: s.excluded)} \\\\")
        body = "\n".join([
            r"\begin{table}[H]", r"\centering", r"\small", r"\setlength{\tabcolsep}{4pt}",
            r"\caption{Thống kê kết quả gán nhãn theo từng mặt bia (số liệu trích trực tiếp từ JSON nộp bài)}",
            r"\label{tab:summary}",
            r"\begin{tabular}{l l r r r r r r r r r r r r}", r"\toprule",
            r"\multirow{2}{*}{Mặt bia} & \multirow{2}{*}{Loại} & \multirow{2}{*}{Ký tự} & \multirow{2}{*}{Box} & "
            r"\multirow{2}{*}{Intact} & \multicolumn{3}{c}{Damaged} & \multirow{2}{*}{Unk.} & \multirow{2}{*}{Exp.} & "
            r"\multirow{2}{*}{@} & \multirow{2}{*}{Sus.} & \multirow{2}{*}{MISS} & \multirow{2}{*}{Excl.} \\",
            r"\cmidrule(lr){6-8}", r" & & & & & M1 & M2 & M3 & & & & & & \\", r"\midrule",
            *rows, r"\bottomrule", r"\end{tabular}", r"\end{table}", ""])
        return self._write("tab_summary.tex", body)

    def stele_of(self, image: str) -> str:
        """Nhãn ``số văn bia/tập`` của một mặt, ví dụ ``6/T1``."""
        code = str(int(image.split(".")[0]))
        for record in self.source:
            if code in record["ky_hieu_vnchn"]:
                return f"{record['so_van_bia']}/T{record['source_file'].split('_')[0].split('-')[1]}"
        raise KeyError(image)

    @staticmethod
    def _other_flags(s: RecordStatistics) -> str:
        parts = [(s.excluded, "Excl."), (s.missing, "MISS"), (s.unknown, "Unk."),
                 (s.expert_prediction, "Exp."), (s.unavailable_font, "@")]
        return ", ".join(f"{name}\\,{n}" for n, name in parts if n) or "--"

    def compact_summary_table(self, notes: dict[str, str]) -> Path:
        """Bảng gọn cho bản tóm tắt 1 trang: số liệu từ JSON + ghi chú của người gán nhãn."""
        stats = self.statistics()
        rows = []
        for s in stats:
            d1, d2, d3 = s.damaged_by_level
            rows.append(f"{s.image.split('.')[0]} & {self.stele_of(s.image)} & {KIND_LABEL[s.kind]} & "
                        f"{s.characters} & {s.boxes} & {d1}/{d2}/{d3} & {s.suspicious} & "
                        f"{self._other_flags(s)} & {notes.get(s.image, '')} \\\\")
        tot = lambda f: sum(f(s) for s in stats)
        levels = "/".join(str(tot(lambda s, i=i: s.damaged_by_level[i])) for i in range(3))
        kinds = {k: tot(lambda s, k=k: s.kind == k) for k in KIND_LABEL}
        rows += [r"\midrule",
                 f"\\textbf{{Tổng}} & & & \\textbf{{{tot(lambda s: s.characters)}}} & "
                 f"\\textbf{{{tot(lambda s: s.boxes)}}} & {levels} & {tot(lambda s: s.suspicious)} & & "
                 f"{kinds['normal']} khớp, {kinds['extra_text']} Extra, {kinds['missing_text']} Missing, "
                 f"{kinds['other']} Other \\\\"]
        body = "\n".join([
            r"\begin{tabularx}{\linewidth}{@{}l c l r r c r l >{\raggedright\arraybackslash}X@{}}", r"\toprule",
            r"Mặt & Bia/tập & Loại & Ký tự & Box & Hư hại M1/2/3 & Sus. & Cờ khác & Ghi chú chính \\",
            r"\midrule", *rows, r"\bottomrule", r"\end{tabularx}", ""])
        return self._write("tab_summary_compact.tex", body)

    # ---- Bảng chỉnh sửa nội dung so với JSON trích xuất ---------------------
    def content_edits_table(self) -> Path:
        differ = TextDiffer()
        rows = []
        for image in self.dataset.images:
            edits = differ.diff(self.source_text(image), self.dataset.original_text(image))
            counts: dict[str, int] = {}
            for e in edits:
                counts[e.describe()] = counts.get(e.describe(), 0) + 1
            desc = "; ".join(d if n == 1 else f"{d} ×{n}" for d, n in counts.items()) \
                or "không đổi ký tự (chỉ chuẩn hoá xuống dòng)"
            rows.append(f"{image.split('.')[0]} & {len(edits)} & {_cjk(desc)} \\\\")
        body = "\n".join([
            r"\begin{longtable}{l c p{0.72\textwidth}}",
            r"\caption{Các thay đổi ký tự ở mục Nguyên văn so với JSON trích xuất (đều đối chiếu với PDF gốc)}",
            r"\label{tab:edits}\\", r"\toprule", r"Mặt bia & Số thay đổi & Nội dung thay đổi \\", r"\midrule",
            r"\endfirsthead", r"\toprule", r"Mặt bia & Số thay đổi & Nội dung thay đổi \\", r"\midrule", r"\endhead",
            *rows, r"\bottomrule", r"\end{longtable}", ""])
        return self._write("tab_content_edits.tex", body)

    # ---- Bảng kết quả kiểm tra tự động ------------------------------------
    def validation_table(self, validator: DatasetValidator) -> Path:
        checks = list(dict.fromkeys(r.check for r in validator.results if r.image != "*"))
        images = list(dict.fromkeys(r.image for r in validator.results if r.image != "*"))
        lookup = {(r.image, r.check): r.passed for r in validator.results}
        head = " & ".join(["Mặt bia", *checks]) + r" \\"
        rows = [" & ".join([i.split(".")[0], *(r"\cmark" if lookup[(i, c)] else r"\xmark" for c in checks)]) + r" \\"
                for i in images]
        body = "\n".join([
            r"\begin{table}[H]", r"\centering", r"\small",
            r"\caption{Kết quả kiểm tra tự động trên bộ JSON cuối cùng}", r"\label{tab:validation}",
            r"\begin{tabular}{l" + " c" * len(checks) + "}", r"\toprule", head, r"\midrule",
            *rows, r"\bottomrule", r"\end{tabular}", r"\end{table}", ""])
        return self._write("tab_validation.tex", body)

    # ---- Phụ lục: nguyên văn đã chuẩn hoá ----------------------------------
    def original_texts(self) -> Path:
        parts = []
        for image in self.dataset.images:
            lines = [_cjk(line) for line in self.dataset.original_text(image).split("\n")]
            n = len(HanNomText.characters(self.dataset.original_text(image)))
            parts += [f"\\subsection*{{Mặt bia {image.split('.')[0]} ({n} ký tự sau chuẩn hoá)}}",
                      r"\begin{quote}\small", " \\\\\n".join(lines), r"\end{quote}", ""]
        return self._write("appendix_original_texts.tex", "\n".join(parts))

    def macros(self, validator: DatasetValidator | None = None) -> Path:
        stats = self.statistics()
        checks = validator.results if validator else []
        values = {
            "NumChecks": len(checks),
            "NumChecksPassed": sum(r.passed for r in checks),
            "NumImages": len(stats),
            "NumChars": sum(s.characters for s in stats),
            "NumBoxes": sum(s.boxes for s in stats),
            "NumDamaged": sum(sum(s.damaged_by_level) for s in stats),
            "NumSuspicious": sum(s.suspicious for s in stats),
            "NumNormal": sum(s.kind == "normal" for s in stats),
            "NumMismatch": sum(s.kind != "normal" for s in stats),
        }
        body = "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in values.items())
        return self._write("macros.tex", body)
