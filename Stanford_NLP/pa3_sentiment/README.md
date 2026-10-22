# PA3 — Sentiment Analysis

> **Tuần 3** · Naive Bayes · [đề gốc](../../Other/Assignment/Week%203/Assignment%20Details.htm)

## 📅 Lộ trình học — Tuần 3

| | |
|---|---|
| **Đồ án** | PA3 Sentiment |
| **Đề bài gốc** | `Other/Assignment/Week 3/Assignment Details.htm` |
| **Video** | 14 bài, tổng **124 phút** (★ bắt buộc: 48′ · ★+◆: 90′) |
| **Slide tổng hợp** | `Other/Slide/Week 3/` |
| **Thư mục bài giảng** | `[3-1]Week 3 -Text Classification and Naive Bayes` · `[3-2]Week 3 - Sentiment Analysis` |

> ### ⚠️ Tuần này có 4 transcript RỖNG — bắt buộc xem video
>
> Bốn bài dưới đây chỉ có file `.txt` 3 byte (transcript hỏng từ bản gốc
> Coursera). Không đọc thay được, phải mở `.mp4`:
>
> | # | Bài | Vì sao quan trọng |
> |---|---|---|
> | `6-4` | Naive Bayes - Learning | → `addExample()` |
> | `6-6` | Multinomial NB - A Worked Example | ★ ví dụ tính tay, **và slide toàn hình** |
> | `6-9` | Practical Issues in Text Classification | log-space, xử lý OOV |
> | `7-3` | Sentiment Lexicons | (mở rộng) |
>
> Riêng `6-6` là bài **không thể bỏ qua**: nó chạy tay từng bước ví dụ
> Multinomial NB, mà slide chỉ có bảng dạng ảnh. Xem có giấy bút.

### Bước 1 — Xem video

★ bắt buộc cho đồ án · ◆ nền tảng, nên xem · ○ mở rộng, xem nếu còn giờ

| | # | Bài giảng | Phút | Vì sao xem |
|---|---|---|---|---|
| | | **▸ [3-1]Week 3 -Text Classification and Naive Bayes** | | |
| ◆ | `6-1` | What is Text Classification | 8:12 |  |
| ★ | `6-2` | Naive Bayes | 3:19 | Ý tưởng cốt lõi, chỉ 3 phút |
| ★ | `6-3` | Formalizing the Naive Bayes Classifier | 9:28 | Công thức argmax → `classify()` |
| ★ | `6-4` | Naive Bayes- Learning | 5:22 | Cách đếm → `addExample()` |
| ◆ | `6-5` | Naive Bayes- Relationship to Language Modeling | 4:35 |  |
| ★ | `6-6` | Multinomial Naive Bayes- A Worked Example | 8:58 | **Xem có giấy bút**. Tự tính lại ví dụ này rồi so với `evaluate.py` |
| ◆ | `6-7` | Precision, Recall, and the F measure | 16:16 |  |
| ★ | `6-8` | Text Classification- Evaluation | 7:17 | Cross-validation — cách `cross_validation_splits()` hoạt động |
| ◆ | `6-9` | Practical Issues in Text Classification | 5:56 |  |
| | | **▸ Sentiment Analysis** | | |
| ◆ | `7-1` | What is Sentiment Analysis | 7:17 |  |
| ★ | `7-2` | Sentiment Analysis- A baseline algorithm | 13:27 | Chính là thuật toán bạn cài, kèm thí nghiệm stop-word của đề |
| ○ | `7-3` | Sentiment Lexicons | 8:37 |  |
| ○ | `7-4` | Learning Sentiment Lexicons | 14:45 |  |
| ○ | `7-5` | Other Sentiment Tasks | 11:01 |  |

Mở một bài giảng (chạy từ thư mục gốc repo):

```bash
open "../../[3-1]Week 3 -Text Classification and Naive Bayes/1. What is Text Classification/6 - 1 - What is Text Classification- (8-12).mp4"
```

**Mẹo tiết kiệm thời gian:** mỗi bài có sẵn transcript `.txt` cạnh file `.mp4`.
Đọc transcript nhanh hơn xem 3–4 lần; chỉ mở video khi cần nhìn hình vẽ hoặc công thức.

```bash
# đọc transcript của một bài
cat "../../[3-1]Week 3 -Text Classification and Naive Bayes/1. What is Text Classification/"*.txt
# tra một khái niệm trong toàn bộ bài giảng của khóa
grep -ril "kneser" --include="*.txt" ../..
```

### Bước 2 — Slide

Slide đi kèm từng bài giảng nằm ngay trong thư mục bài đó (`slides_*.pdf`).
Bản tổng hợp cả tuần — **dùng bản này để ôn** — ở `Other/Slide/Week 3/`:

- `[1]naivebayes.pdf`
- `[2]sentiment.pdf`

```bash
open "../../Other/Slide/Week 3/"
```

### Bước 3 — Đọc

Nguồn: `Other/Reading/Week 3/Suggested Readings.txt`

- MR+S Chapter 13: Text classification and Naive Bayes, 234-250
- Bo Pang, Lillian Lee, and Shivakumar Vaithyanathan. 2002. Thumbs up? Sentiment Classification using Machine Learning Techniques. Proceedings of EMNLP, 79--86
- For those of you interested in further depth, we highly recommend Christopher Potts' Sentiment Tutorial
- http://sentiment.christopherpotts.net/

> **Số chương theo J+M ấn bản 2** — đúng với file PDF trong `Other/Ebook/`.
> Đừng tra bằng bản 3rd edition online, số chương lệch hoàn toàn.

```bash
open "../../Other/Ebook/Speech and Language Processing"*.pdf
ls "../../Other/Reading/Week 3/"
```

### Bước 4 — Kế hoạch 7 ngày

| | |
|---|---|
| **Ngày 1-2** | Xem nhóm 6-x (~69 phút). **Bài 6-6 xem có giấy bút.** |
| **Ngày 3** | Xem 7-1, 7-2. Đọc MR+S chương 13 + bài báo Pang & Lee. |
| **Ngày 4** | Tự tính lại ví dụ trong video 6-6 bằng tay. Đối chiếu với công thức trong `classify()`. |
| **Ngày 5** | Cài `addExample()` và `classify()`. Chạy `evaluate.py --both`. |
| **Ngày 6** | Thí nghiệm stop-word. Trả lời câu hỏi của đề trong NOTES.md — giải thích CƠ CHẾ, không chỉ ghi số. |
| **Ngày 7** | Thử binarized NB. Error analysis 20 review sai. Viết báo cáo. |

### Bước 5 — Tự kiểm tra

Trả lời **không nhìn tài liệu**. Đây mới là thước đo bạn đã học được gì —
pass hết TODO mà tịt mấy câu này nghĩa là bạn mới có repo xanh, chưa có kiến thức.

| | Câu hỏi | Nếu bí, xem lại |
|---|---|---|
| 1 | Naive Bayes 'naive' ở chỗ nào? Giả định đó sai thế nào trong thực tế? | video 6-3 |
| 2 | Vì sao |V| phải là vocabulary toàn cục, không phải riêng từng lớp? | video 6-6; tự tính lại ví dụ |
| 3 | Vì sao lọc stop-word lại LÀM GIẢM accuracy? | thí nghiệm của chính bạn + video 7-2 |
| 4 | Vì sao phải cộng log thay vì nhân xác suất? | video 6-9 |
| 5 | Binarized NB khác NB thường ở đâu, vì sao nó tốt hơn cho sentiment? | video 7-2, Pang & Lee 2002 |
| 6 | Accuracy 0.95 trên dữ liệu 99% một lớp nói lên điều gì? | video 6-7 |

---
## Đề bài

Phân loại review phim thành **pos** / **neg** bằng **Multinomial Naive Bayes**
với **Laplace smoothing**, theo pseudocode MR+S trang 260.

- Feature là **từ**
- Cộng **log**-prob của từng token
- Quyết định nhị phân
- Đánh giá bằng **10-fold cross-validation**

Và một thí nghiệm bắt buộc: chạy lại **có lọc stop-word**, rồi trả lời câu
hỏi của đề — *lọc stop-word có cải thiện accuracy không?*

## Ngưỡng đạt

**~0.81** (10-fold CV, polarity dataset v2.0).

Bảng chẩn đoán nhanh:

| Accuracy | Nghĩa là |
|---|---|
| ~0.50 | đoán bừa — bug nghiêm trọng |
| ~0.78 | thiếu smoothing / chưa dùng log |
| **~0.81** | ✅ đúng |
| >0.90 | rò rỉ data — đang test trên data đã train |

Trên data mẫu kèm sẵn trong repo, cài đúng cho **~0.80**.

## Chạy

```bash
make pa3
# hoặc
python3 evaluate.py            # không lọc stop-word
python3 evaluate.py -f         # có lọc
python3 evaluate.py --both     # cả hai + bảng so sánh   ← dùng cái này
python3 evaluate.py --errors   # ghi review sai vào NOTES.md
pytest tests -q
```

## Chỗ cần sửa

Đề bài nói rõ: **chỉ** `addExample()` và `classify()` trong `naive_bayes.py`.

Lý do trong đề gốc: script `Submit` chỉ gọi đúng hai hook này, `main()` không
được thực thi. Ta giữ nguyên ràng buộc đó — nó buộc bạn tách bạch giữa "học
thống kê" và "ra quyết định", vốn là cấu trúc đúng của mọi classifier.

## Công thức

```
score(c) = log P(c) + Σ_w log P(w|c)

P(c)   = số_doc_lớp_c / tổng_số_doc
P(w|c) = (count(w,c) + 1) / (total_words(c) + |V|)
```

**|V| là vocabulary TOÀN CỤC** (gộp cả 2 lớp), không phải vocab riêng từng
lớp. Đây là lỗi phổ biến nhất của bài này và nó kéo accuracy xuống ~0.65.

Từ ngoài vocabulary: **bỏ qua**. Theo MR+S, nó cộng cùng một hằng số vào cả
hai lớp nên không ảnh hưởng argmax.

## Bẫy thường gặp

| Bẫy | Biểu hiện | Cách sửa |
|---|---|---|
| Nhân xác suất thay vì cộng log | mọi score = 0.0 | dùng `math.log` |
| |V| riêng từng lớp | acc ~0.65 | dùng `len(self.vocabulary)` toàn cục |
| Quên `log P(c)` | luôn đoán một lớp | thêm prior |
| Train cả trên test fold | acc >0.90 | `cross_validation_splits()` đã lo |
| Đếm document thay vì token | acc lệch nhẹ | multinomial đếm **token** |

## Kiến thức liên quan

- Video: `[3-1]` (9 bài), đặc biệt bài 6 *Multinomial Naive Bayes - A Worked Example*
- Slide: `Other/Slide/Week 3/[1]naivebayes.pdf`, `[2]sentiment.pdf`
- Sách: MR+S chương 13 (tr. 234–250)
- Bài báo: Pang, Lee & Vaithyanathan 2002 (`Other/Reading/Week 3/`)
