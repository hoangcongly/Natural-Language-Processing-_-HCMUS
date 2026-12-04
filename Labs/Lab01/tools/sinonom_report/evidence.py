"""Danh mục các trường hợp cần đối chiếu PDF ↔ văn bia (minh chứng cho báo cáo).

Mỗi ``EvidenceCase`` mô tả: đoạn PDF cần chụp (tập, trang, khung toạ độ theo
point) và các *neo* (chuỗi nhãn) để định vị vùng tương ứng trên ảnh văn bia.
Các khung PDF được xác định thủ công khi đối chiếu, nên được khai báo ở đây
dưới dạng dữ liệu thay vì rải rác trong mã.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class PdfClip:
    volume: int                                  # 1 = Tập 1, 2 = Tập 2
    page_index: int                              # chỉ số trang trong file PDF được cấp (0-based)
    rect: tuple[float, float, float, float]      # x0, y0, x1, y1 (point)


@dataclass(frozen=True)
class SteleAnchor:
    text: str                                    # chuỗi nhãn liên tiếp; 〇 đại diện box MISS
    emphasize: tuple[int, ...] = ()              # vị trí (0-based, trong anchor) cần tô nổi bật
    pad: float = 110
    ids: tuple[int, ...] = ()                    # Box ID của chuỗi, dùng khi bản ghi không lưu nhãn (Other)


@dataclass(frozen=True)
class EvidenceCase:
    key: str
    image: str
    title: str
    pdf: tuple[PdfClip, ...]
    stele: tuple[SteleAnchor, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class SummaryStrip:
    key: str                                     # tên hình: summary_<key>.jpg
    image: str
    pieces: tuple[SteleAnchor, ...]              # mỗi đoạn nằm trong một cột, xếp từ trên xuống theo thứ tự đọc


@dataclass(frozen=True)
class OtherPanel:
    """Một chỗ lệch của ảnh Other: dòng PDF và vùng bia tương ứng (hình summary_<key>_pdf/_bia)."""
    key: str
    image: str
    pdf: PdfClip
    pdf_marks: tuple[tuple[float, float, float, float], ...]   # khung cần tô trên PDF (point, toạ độ trang)
    regions: tuple[tuple[float, float, float, float], ...]     # vùng bia (pixel gốc), ghép ngang từ phải sang trái
    emphasize: tuple[int, ...]                                  # Box ID cần tô trên bia


CASES: tuple[EvidenceCase, ...] = (
    EvidenceCase(
        "08456_yue", "08456.jpg", "08456 – PDF lặp chữ 約 (…誓約，約付與…)",
        (PdfClip(1, 2, (50, 398, 410, 446)),),
        (SteleAnchor("端言誓約付與", emphasize=(3,)),),
    ),
    EvidenceCase(
        "08456_dai", "08456.jpg", "08456 – khuyên tròn 〇 (viết đài) trong PDF, trên bia là khoảng trống/nâng cột",
        (PdfClip(1, 2, (50, 286, 410, 320)),),
        (SteleAnchor("社有", emphasize=(1,), pad=90), SteleAnchor("佛寺自", emphasize=(0,), pad=90)),
    ),
    EvidenceCase(
        "08457_shi", "08457.jpg", "08457 – PDF ghi 「阮文石、阮文石」, bia chỉ khắc một lần",
        (PdfClip(1, 3, (45, 50, 420, 88)),),
        (SteleAnchor("得堅阮文石阮文年", emphasize=(2, 3, 4)),),
    ),
    EvidenceCase(
        "11508_zi", "11508.jpg", "11508 – PDF ghi 「壻子阮世家」, bia: 壻 cuối cột 1, 阮世家 đầu cột 2 (không có 子)",
        (PdfClip(2, 12, (50, 212, 410, 250)),),
        (SteleAnchor("氏縈壻", emphasize=(2,), pad=90, ids=(34, 35, 36)),
         SteleAnchor("阮世家", emphasize=(0,), pad=90, ids=(37, 38, 39))),
    ),
    EvidenceCase(
        "11509_shi", "11509.jpg", "11509 – PDF ghi 「時」 riêng một dòng; trên bia khắc dị thể 旹 nhỏ trước cột 景興",
        (PdfClip(2, 13, (60, 250, 330, 300)),),
        (SteleAnchor("時景", emphasize=(0,), pad=160),),
    ),
    EvidenceCase(
        "11509_zan", "11509.jpg", "11509 – PDF ghi 「讃曰：」 (JSON trích xuất làm rơi chữ 讃)",
        (PdfClip(2, 13, (60, 56, 330, 92)),),
        (SteleAnchor("讃曰", emphasize=(0,), pad=100),),
    ),
    EvidenceCase(
        "12867_gong", "12867.jpg", "12867 – PDF ghi 「三等供田」, bia khắc 「叄等田」 (không có 供)",
        (PdfClip(2, 4, (50, 438, 410, 472)),),
        (SteleAnchor("三等田一所", emphasize=(1, 2)),),
    ),
    EvidenceCase(
        "12867_li", "12867.jpg", "12867 – PDF ghi 「阮維儷」 (JSON trích xuất đọc nhầm 儷 thành 𫣞)",
        (PdfClip(2, 4, (50, 282, 410, 318)),),
        (SteleAnchor("維儷", emphasize=(1,), pad=90),),
    ),
    EvidenceCase(
        "12884_li", "12884.jpg", "12884 – PDF ghi 「黎朝龍德」 (JSON làm rơi chữ 黎)",
        (PdfClip(2, 4, (50, 474, 410, 548)),),
        (SteleAnchor("黎朝龍", emphasize=(0,), pad=80),),
    ),
    EvidenceCase(
        "12886_zan", "12886.jpg", "12886 – PDF ghi 「讃曰：」 (JSON làm rơi chữ 讃)",
        (PdfClip(2, 3, (50, 258, 300, 282)),),
        (SteleAnchor("讃曰", emphasize=(0,), pad=100),),
    ),
    EvidenceCase(
        "12231_miss", "12231.jpg", "12231 – bia có khuyên tròn 〇 trước 后神 nhưng PDF không ghi (MISS)",
        (PdfClip(2, 18, (50, 262, 410, 318)),),
        (SteleAnchor("為本村〇后", emphasize=(3,), pad=90),),
    ),
    EvidenceCase(
        "12231_restore", "12231.jpg", "12231 – các chữ JSON làm rơi/đọc sai so với PDF: 叶, 爱処, 是",
        (PdfClip(2, 18, (50, 262, 410, 318)), PdfClip(2, 18, (50, 358, 410, 390))),
        (SteleAnchor("叶里計", emphasize=(0,), pad=70), SteleAnchor("渑爱処", emphasize=(1, 2), pad=70),
         SteleAnchor("異□乃是", emphasize=(3,), pad=70)),
    ),
)

# Bản tóm tắt 1 trang: mỗi ảnh lệch lấy một đoạn cột ở chỗ lệch (cắt sát một cột, các ảnh cùng cỡ chữ)
SUMMARY_STRIPS: tuple[SummaryStrip, ...] = (
    SummaryStrip("08456_yue", "08456.jpg", (SteleAnchor("此端言誓約付與", emphasize=(4,)),)),
    SummaryStrip("08457_shi", "08457.jpg", (SteleAnchor("阮文石阮文年", emphasize=(0, 1, 2)),)),
    SummaryStrip("12867_gong", "12867.jpg", (SteleAnchor("三等田一所同局", emphasize=(1, 2)),)),
    SummaryStrip("12231_miss", "12231.jpg", (SteleAnchor("夫妻為本村〇后", emphasize=(5,)),)),
)

# 11508 (Other): Box ID theo source_mismatches.json; khung PDF lấy từ toạ độ từng chữ (rawdict) của trang 307, Tập 2
SUMMARY_OTHER: tuple[OtherPanel, ...] = (
    # bia có 富貴 (#1, #2) và 康寧 (#316, #317) hai bên tiêu đề, PDF chỉ ghi 后神碑記
    OtherPanel("11508_thieu", "11508.jpg", PdfClip(2, 12, (78, 203, 297.5, 234.5)), (),
               ((640, 1650, 3000, 2020),), (1, 2, 316, 317)),
    # PDF 「阮氏縈、壻子阮世家、阮公機」: 子 không có trên bia (壻 #36 cuối cột, 阮 #37 đầu cột sau)
    OtherPanel("11508_zi", "11508.jpg", PdfClip(2, 12, (137.5, 235, 278.5, 251)), ((191.8, 236.2, 203.2, 249.7),),
               ((2729, 5888, 2905, 6241), (2550, 2301, 2727, 2698)), (36, 37)),
    # PDF 「我〇親父…，〇親母黃氏」: bia không khắc 〇, hai cột bắt đầu bằng 親 (#88, #103) viết cao hơn
    OtherPanel("11508_dai", "11508.jpg", PdfClip(2, 12, (158.5, 283, 395.5, 299)),
               ((170.8, 284.2, 181.6, 297.6), (340.8, 284.2, 352.2, 297.6)), ((1820, 2180, 2540, 2600),), (88, 103)),
)

# Các cặp chữ nhỏ khắc song song cuối cột ở mặt 08457 (tách thành 2 box, đọc ô phải trước)
PAIRED_GLYPHS_08457 = ("萬郁", "伯行", "文毅", "三敬", "如鄰", "智述", "文址", "忌臘")
