# Lab 01: Gán Nhãn Dữ Liệu Văn Bia Chữ Hán Nôm

> **Môn học**: Xử lý Ngôn ngữ Tự nhiên (Natural Language Processing)  
> **Trường**: Đại học Khoa học Tự nhiên - ĐHQG-HCM (HCMUS)  
> **Tác giả / Sinh viên**: Hoàng Công Lý (Dữ liệu phân công: `student_020`)

---

## 1. Giới thiệu bài thực hành

Bài thực hành tập trung vào việc chuẩn bị và xây dựng tập dữ liệu chất lượng cao cho bài toán nhận dạng chữ Hán Nôm cổ (Sino-Nôm Inscription Optical Character Recognition & Verification) từ các thác bản văn bia lịch sử Việt Nam.

Quy trình sử dụng công cụ **SinoNom Annotation** kết hợp pipeline phát hiện ký tự (character detection & damage assessment) và giao diện Gradio để gán nhãn, kiểm tra, hiệu chỉnh:
- Bounding box từng ký tự trên ảnh thác bản.
- Thứ tự đọc (reading order) của văn bia.
- Tình trạng ký tự (nguyên vẹn - intact, hư hại - damaged, không xác định - unknown, tự suy đoán chuyên gia - expert prediction).
- Đối soát văn bản nguyên văn chữ Hán Nôm so với nội dung khắc trên văn bia thực tế.

---

## 2. Cấu trúc thư mục

```
Labs/Lab01/
├── annotation-sinonom.ipynb      # Notebook thực thi pipeline gán nhãn trên Kaggle GPU
├── data/
│   ├── images/                   # 9 ảnh thác bản bia Hán Nôm được phân công
│   │   ├── 08456.jpg
│   │   ├── 08457.jpg
│   │   ├── 11508.jpg
│   │   ├── 11509.jpg
│   │   ├── 12231.jpg
│   │   ├── 12867.jpg
│   │   ├── 12884.jpg
│   │   ├── 12885.jpg
│   │   └── 12886.jpg
│   ├── pdf_nguon/                # Tài liệu văn bia tra cứu & tài liệu hướng dẫn
│   │   ├── [Tutorial] Tool Gán nhãn chữ Nôm (1).pdf
│   │   ├── Tap-1_Bia-Hau-the-ki-XVII_760-trang.pdf
│   │   └── Tap-2_Bia-Hau-the-ki-XVIII_648-trang.pdf
│   └── student_020.json          # File JSON phân công dữ liệu (chứa nguyên văn, phiên âm, toát yếu)
├── result/                       # Kết quả gán nhãn CUỐI CÙNG (đã gộp 2 phiên Kaggle)
│   ├── inscription_content.json  # Nội dung văn bia đã kiểm tra, chuẩn hoá theo PDF
│   ├── text_annotations.json     # 4 mặt khớp hoàn toàn (11509, 12884, 12885, 12886)
│   ├── source_mismatches.json    # 5 mặt có chênh lệch nguồn (4 extra_text, 1 missing_text)
│   └── sessions/                 # Bản Download All gốc của từng phiên (dùng để gộp lại)
├── submission/                   # Bộ nộp bài: 3 file JSON + summary.pdf (nén thành <MSSV>.zip)
├── report/                       # LaTeX (XeLaTeX + xeCJK): main.pdf (đầy đủ) + summary.pdf (1 trang A4); build: `make`
│   ├── main.tex, hcmus-report.sty, content/, ref/ref.bib
│   ├── generated/                # Bảng/macro sinh tự động từ JSON (đừng sửa tay)
│   ├── figures/                  # Hình minh chứng, tổng quan, ảnh chụp giao diện
│   └── fonts/                    # NomNaTong.ttf, SimSun.ttf (lấy từ SinoNom-Annotation/fonts)
├── tools/sinonom_report/         # Package Python (OOP) hậu kiểm: gộp phiên, kiểm tra, sinh hình/bảng
└── README.md                     # Tài liệu hướng dẫn chi tiết bài Lab 01
```

---

## 3. Dữ liệu phân công (`student_020`)

Các bài văn bia phân công trong tập dữ liệu `student_020.json` bao gồm:
- **Ký hiệu VNCHN 8456, 8457**: *Hậu Phật bi kí / Khánh Quang tự (後佛碑記 / 慶光寺)* — Niên đại Phúc Thái 7 (1649) và Tân Mão (1651). Thác bản tại chùa Khánh Quang, xã Trung Lăng, huyện Tiên Lãng, Hải Phòng.
- **Ký hiệu VNCHN 11508, 11509**: *Hậu Thần bi kí / Vạn đại di phương (后神碑記 / 萬代貽芳)* — Cảnh Hưng 15 (1754), miếu xã Cập Nhất, Thanh Hà, Hải Dương.
- **Ký hiệu VNCHN 12231**: *Bản thôn Hậu Thần bi (本村后神碑)* — Cảnh Hưng 36 (1775), đình thôn Sư, xã Nhân Lý, Nam Sách, Hải Dương.
- **Ký hiệu VNCHN 12867, 12884, 12885, 12886**: *Diên Phúc thiền tự / Hậu Phật bi kí (延福禪寺 / 後佛碑記)* — Niên đại Long Đức thứ 4 (1735), chùa Diên Phúc, Liễu Chàng, Gia Lộc, Hải Dương.

---

## 4. Hướng dẫn chạy quy trình gán nhãn

1. Mở file `annotation-sinonom.ipynb` trên **Kaggle Notebooks** (khuyến nghị môi trường có GPU T4 x2 hoặc P100).
2. Clone repository [SinoNom-Annotation](https://github.com/VongHaiYen11/SinoNom-Annotation) và cấu hình checkpoint model text detection / damage detection.
3. Tải lên tập dữ liệu ảnh (`data/images/`) và file JSON phân công (`data/student_020.json`).
4. Khởi chạy app Gradio (`gradio/app.py` với cờ `--share`).
5. Truy cập link Public URL Gradio để thực hiện gán nhãn, chỉnh sửa bbox và xuất kết quả `annotations.zip`.
6. Giải nén file kết quả vào thư mục `result/`.
7. Nếu tải nhiều lần, gộp bằng: `cd tools && python -m sinonom_report merge ../result/sessions/*.zip` (ảnh trùng giữ bản mới nhất).

---

## 5. Kết quả

| Mặt bia | Loại | Ký tự | Box | Ghi chú chính |
|:--|:--|--:|--:|:--|
| 08456 | Extra | 323 | 319 | PDF có 3 khuyên tròn 〇 (bia không khắc) + lặp chữ 約 |
| 08457 | Extra | 317 | 314 | PDF lặp 「阮文石」; tách 8 cặp chữ nhỏ khắc song song |
| 11508 | Extra | 316 | 313 | PDF có 〇〇 + 子 không khắc; sửa lệch nhãn 219/313 box của bản nháp |
| 11509 | Khớp | 124 | 124 | Trả lại 讃 theo PDF; 時 khắc dạng 旹; sửa lệch nhãn 86/122 box |
| 12231 | Missing | 300 | 301 | Bia có khuyên tròn 〇 PDF không ghi (MISS); 3 □, 1 Expert |
| 12867 | Extra | 235 | 234 | PDF 「三等供田」, bia 「叄等田」; sửa 𫣞→儷 theo PDF |
| 12884 | Khớp | 74 | 74 | Trả lại 黎 theo PDF |
| 12885 | Khớp | 92 | 92 | |
| 12886 | Khớp | 61 | 61 | Trả lại 讃 theo PDF; thứ tự đọc đặc biệt |

Tổng: **1832 box / 1842 ký tự**, 183 ô hư hại (138/42/3), 81 ô Suspicious; kiểm tra tự động đạt **37/37**.
Bản tóm tắt 1 trang A4 (nộp bài): `submission/summary.pdf`. Báo cáo đầy đủ kèm minh chứng đối chiếu PDF ↔ bia: `report/main.pdf`.

## 6. Build báo cáo và chạy hậu kiểm

```bash
cd tools && pip install -r requirements.txt
python -m sinonom_report report        # kiểm tra + sinh report/figures, report/generated
cd ../report && make && make submit   # cần XeLaTeX + gói xeCJK; font đặt trong report/fonts/
                                      # MSSV, tên giảng viên: điền trong report/info.tex
```
