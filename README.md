# Natural Language Processing — HCMUS

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-F37626?style=for-the-badge&logo=jupyter&logoColor=white)](https://jupyter.org/)
[![HCMUS](https://img.shields.io/badge/HCMUS-NLP%20Coursework-005BAC?style=for-the-badge)](https://www.hcmus.edu.vn/)

Kho lưu trữ mã nguồn, bài thực hành (Labs) và bài tập lập trình (Programming Assignments) của môn **Xử lý Ngôn ngữ Tự nhiên (Natural Language Processing)** tại **Trường Đại học Khoa học Tự nhiên — ĐHQG TP.HCM (HCMUS)**.

---

## 🗂️ Cấu trúc thư mục (Repository Structure)

Toàn bộ kho lưu trữ được quy hoạch khoa học thành hai phân hệ chính:
1. **`Labs/`**: Các bài thực hành đồ án môn học theo chương trình HCMUS.
2. **`Stanford_NLP/`**: Hệ thống bài tập lập trình NLP kinh điển (Stanford CS124 / CS224N của Dan Jurafsky & Chris Manning).

```
Natural-Language-Processing-_-HCMUS/
│
├── Labs/                                # Các bài thực hành theo chương trình HCMUS
│   └── Lab01/                           # Lab 01: Gán nhãn dữ liệu văn bia chữ Hán Nôm
│       ├── annotation-sinonom.ipynb     # Pipeline chạy trên Kaggle GPU (SinoNom-Annotation)
│       ├── data/                        # Dữ liệu nguồn: student_020.json, images/, pdf_nguon/
│       ├── result/                      # Kết quả gán nhãn: inscription_content, source_mismatches,...
│       └── README.md                    # Chi tiết bài Lab 01
│
├── Stanford_NLP/                        # Các bài tập NLP kinh điển (Stanford NLP)
│   ├── common/                          # Thư viện dùng chung (metrics, tokenizer, edit distance,...)
│   ├── pa1_spamlord/                    # PA1: Regex & Information Extraction
│   ├── pa2_autocorrect/                 # PA2: Language Modeling & Spelling Correction
│   ├── pa3_sentiment/                   # PA3: Naive Bayes Sentiment Classification
│   ├── pa4_ner/                         # PA4: Maximum Entropy / MEMM Named Entity Recognition
│   ├── pa5_pcfg/                        # PA5: Probabilistic Context-Free Grammars
│   ├── pa6_cky/                         # PA6: CKY Syntactic Parsing
│   ├── pa7_ir/                          # PA7: Information Retrieval & Vector Space Model
│   ├── pa8_qa/                          # PA8: Factoid Question Answering System
│   ├── Makefile                         # Lệnh test và đánh giá tự động cho từng PA
│   ├── requirements.txt                 # Dependencies cho Stanford NLP
│   └── README.md                        # Hướng dẫn chi tiết hệ thống bài tập Stanford
│
├── .gitignore
└── README.md                            # Tài liệu tổng quan kho lưu trữ
```

---

## 📚 1. Danh sách bài thực hành HCMUS (`Labs/`)

| Bài Lab | Nội dung chính | Trạng thái | Chi tiết |
|:---|:---|:---:|:---:|
| **[Lab 01](Labs/Lab01/)** | Gán nhãn & đối soát văn bia Hán Nôm (Sino-Nôm Inscription Annotation with Gradio & Detection Model) | ✅ Hoàn thành | [Xem chi tiết](Labs/Lab01/README.md) |
| **Lab 02+** | *Đang tiếp tục cập nhật theo tiến độ học kỳ* | ⏳ Sắp ra mắt | — |

---

## 🏛️ 2. Hệ thống bài tập Stanford NLP (`Stanford_NLP/`)

Hệ thống 8 bài tập lập trình kinh điển dựa trên giáo trình của Dan Jurafsky & Chris Manning:

* **[PA1 — SpamLord](Stanford_NLP/pa1_spamlord/)**: Trích xuất email và số điện thoại bằng biểu thức chính quy (Regular Expressions) tinh chỉnh.
* **[PA2 — Autocorrect](Stanford_NLP/pa2_autocorrect/)**: Mô hình sửa lỗi chính tả sử dụng Noisy Channel Model kết hợp N-gram Language Model.
* **[PA3 — Sentiment](Stanford_NLP/pa3_sentiment/)**: Bộ phân loại cảm xúc văn bản Naive Bayes kèm phân tích lỗi (Error Analysis).
* **[PA4 — NER](Stanford_NLP/pa4_ner/)**: Nhận dạng thực thể có tên với Maximum Entropy Markov Model (MEMM).
* **[PA5 — PCFG](Stanford_NLP/pa5_pcfg/)**: Xây dựng văn phạm phi ngữ cảnh xác suất (Probabilistic Context-Free Grammar).
* **[PA6 — CKY Parser](Stanford_NLP/pa6_cky/)**: Cài đặt thuật toán phân tích cú pháp CKY (Cocke-Younger-Kasami) từ đầu.
* **[PA7 — Information Retrieval](Stanford_NLP/pa7_ir/)**: Hệ thống tìm kiếm văn bản dựa trên không gian vector, TF-IDF và Cosine Similarity.
* **[PA8 — Question Answering](Stanford_NLP/pa8_qa/)**: Hệ thống trả lời câu hỏi thực tế (Who/Where) khai thác Wikipedia và tìm kiếm web.

> Xem hướng dẫn chạy và đánh giá chi tiết trong **[Stanford_NLP/README.md](Stanford_NLP/README.md)**.

---

## 👤 Tác giả

* **Hoàng Công Lý**
* **Trường Đại học Khoa học Tự nhiên — ĐHQG TP.HCM**
* Email: [congglyyy@gmail.com](mailto:congglyyy@gmail.com)
* GitHub: [@hoangcongly](https://github.com/hoangcongly)
