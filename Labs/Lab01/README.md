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
├── result/                       # Kết quả xuất ra sau quá trình gán nhãn và đối soát
│   ├── inscription_content.json  # Nội dung văn bia đã chuẩn hóa và ánh xạ
│   ├── source_mismatches.json    # Chi tiết bounding box, kiểm tra sai khác giữa ảnh và văn bản
│   └── text_annotations.json     # Chú thích văn bản xuất ra từ tool
└── README.md                     # Tài liệu hướng dẫn chi tiết bài Lab 01
```

---

## 3. Dữ liệu phân công (`student_020`)

Các bài văn bia phân công trong tập dữ liệu `student_020.json` bao gồm:
- **Ký hiệu VNCHN 8456, 8457**: *Hậu Phật bi kí / Khánh Quang tự (後佛碑記 / 慶光寺)* — Niên đại Phúc Thái 7 (1649) và Tân Mão (1651). Thác bản tại chùa Khánh Quang, xã Trung Lăng, huyện Tiên Lãng, Hải Phòng.
- **Ký hiệu VNCHN 11508, 11509**: Bia Hậu Phật chùa Linh Thông.
- **Ký hiệu VNCHN 12231**: Bia chùa Càn Niệm.
- **Ký hiệu VNCHN 12867, 12884, 12885, 12886**: *Diên Phúc thiền tự / Hậu Phật bi kí (延福禪寺 / 後佛碑記)* — Niên đại Long Đức thứ 4 (1735), chùa Diên Phúc, Liễu Chàng, Gia Lộc, Hải Dương.

---

## 4. Hướng dẫn chạy quy trình gán nhãn

1. Mở file `annotation-sinonom.ipynb` trên **Kaggle Notebooks** (khuyến nghị môi trường có GPU T4 x2 hoặc P100).
2. Clone repository [SinoNom-Annotation](https://github.com/VongHaiYen11/SinoNom-Annotation) và cấu hình checkpoint model text detection / damage detection.
3. Tải lên tập dữ liệu ảnh (`data/images/`) và file JSON phân công (`data/student_020.json`).
4. Khởi chạy app Gradio (`gradio/app.py` với cờ `--share`).
5. Truy cập link Public URL Gradio để thực hiện gán nhãn, chỉnh sửa bbox và xuất kết quả `annotations.zip`.
6. Giải nén file kết quả vào thư mục `result/`.
