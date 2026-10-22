# PA7 — Information Retrieval

> **Tuần 7** · Boolean + Ranked Retrieval · [đề gốc](../../Other/Assignment/Week%207/Assignment%20Details.htm)

## 📅 Lộ trình học — Tuần 7

| | |
|---|---|
| **Đồ án** | PA7 IR |
| **Đề bài gốc** | `Other/Assignment/Week 7/Assignment Details.htm` |
| **Video** | 13 bài, tổng **123 phút** (★ bắt buộc: 72′ · ★+◆: 103′) |
| **Slide tổng hợp** | `Other/Slide/Week 7/` |
| **Thư mục bài giảng** | `[7-1]Week 7 - Information Retrieval` · `[7-2]Week 7 - Ranked Information Retrieval` |

### Bước 1 — Xem video

★ bắt buộc cho đồ án · ◆ nền tảng, nên xem · ○ mở rộng, xem nếu còn giờ

| | # | Bài giảng | Phút | Vì sao xem |
|---|---|---|---|---|
| | | **▸ Information Retrieval** | | |
| ◆ | `18-1` | Introduction to Information Retrieval | 9:16 |  |
| ◆ | `18-2` | Term-Document Incidence Matrices | 8:59 |  |
| ★ | `18-3` | The Inverted Index | 10:42 | → `index()` và `get_posting()` |
| ★ | `18-4` | Query Processing with the Inverted Index | 6:43 | Giao posting list → `boolean_retrieve()` |
| ○ | `18-5` | Phrase Queries and Positional Indexes | 19:45 |  |
| | | **▸ Ranked Information Retrieval** | | |
| ◆ | `19-1` | Introducing Ranked Retrieval | 4:27 |  |
| ★ | `19-2` | Scoring with the Jaccard Coefficient | 5:06 | Vì sao Jaccard tệ — baseline bạn sẽ thay thế |
| ★ | `19-3` | Term Frequency Weighting | 5:59 | log tần suất → phần `l` của ltc |
| ★ | `19-4` | Inverse Document Frequency Weighting | 10:16 | idf → phần `t` của ltc |
| ★ | `19-5` | TF-IDF Weighting | 3:42 |  |
| ★ | `19-6` | The Vector Space Model | 16:22 | Vì sao phải chuẩn hoá theo độ dài → phần `c` |
| ★ | `19-7` | Calculating TF-IDF Cosine Scores | 12:47 | **Đề chỉ đích danh slide 5 của bài này cho công thức, slide 2-3 cho ký hiệu SMART `ltc.lnn`** |
| ◆ | `19-8` | Evaluating Search Engines | 9:02 |  |

Mở một bài giảng (chạy từ thư mục gốc repo):

```bash
open "../../[7-1]Week 7 - Information Retrieval/1. Introduction to Information Retrieval/18 - 1 - Introduction to Information Retrieval (9-16).mp4"
```

**Mẹo tiết kiệm thời gian:** mỗi bài có sẵn transcript `.txt` cạnh file `.mp4`.
Đọc transcript nhanh hơn xem 3–4 lần; chỉ mở video khi cần nhìn hình vẽ hoặc công thức.

```bash
# đọc transcript của một bài
cat "../../[7-1]Week 7 - Information Retrieval/1. Introduction to Information Retrieval/"*.txt
# tra một khái niệm trong toàn bộ bài giảng của khóa
grep -ril "kneser" --include="*.txt" ../..
```

### Bước 2 — Slide

Slide đi kèm từng bài giảng nằm ngay trong thư mục bài đó (`slides_*.pdf`).
Bản tổng hợp cả tuần — **dùng bản này để ôn** — ở `Other/Slide/Week 7/`:

- `[1]ir-1-public.pdf`
- `[2]ir-2-public.pdf`

```bash
open "../../Other/Slide/Week 7/"
```

### Bước 3 — Đọc

Nguồn: `Other/Reading/Week 7/Suggested Readings.txt`

- MR+S Chapter 1: Boolean Retrieval
- MR+S Chapter 2: Term vocabulary and postings list, section 2.4
- MR+S Chapter 6: Scoring, term weighting, and the vector space model
- parts of Chapter 8 Evaluation in Information Retrieval

> **Số chương theo J+M ấn bản 2** — đúng với file PDF trong `Other/Ebook/`.
> Đừng tra bằng bản 3rd edition online, số chương lệch hoàn toàn.

```bash
open "../../Other/Ebook/Speech and Language Processing"*.pdf
ls "../../Other/Reading/Week 7/"
```

### Bước 4 — Kế hoạch 7 ngày

| | |
|---|---|
| **Ngày 1** | Xem nhóm 18-x (~55 phút). Đọc MR+S chương 1 và 2.4. |
| **Ngày 2** | Cài `index()`, `get_posting()`, `boolean_retrieve()`. Chạy `evaluate.py` — 2 phần đầu phải xanh. |
| **Ngày 3-4** | Xem nhóm 19-x (~68 phút). **19-7 là bài then chốt.** Đọc MR+S chương 6. |
| **Ngày 5** | Cài `compute_tfidf()`. Đối chiếu giá trị với solutions.txt. |
| **Ngày 6** | Cài `rank_retrieve()`. Nếu thứ tự đúng mà giá trị lệch → bạn đang nhân idf vào query. |
| **Ngày 7** | So Jaccard vs cosine. Thử positional index (video 18-5). Viết báo cáo. |

### Bước 5 — Tự kiểm tra

Trả lời **không nhìn tài liệu**. Đây mới là thước đo bạn đã học được gì —
pass hết TODO mà tịt mấy câu này nghĩa là bạn mới có repo xanh, chưa có kiến thức.

| | Câu hỏi | Nếu bí, xem lại |
|---|---|---|
| 1 | Vì sao trọng số query KHÔNG nhân idf? | video 19-7, slide 2-3; ký hiệu ltc.lnn |
| 2 | Jaccard hỏng ở ba điểm nào? | video 19-2 |
| 3 | idf của một từ xuất hiện trong MỌI document bằng bao nhiêu? Ý nghĩa? | video 19-4; tự tính |
| 4 | Vì sao phải chuẩn hoá theo độ dài vector document? | video 19-6 |
| 5 | Inverted index tiết kiệm gì so với term-document matrix? | video 18-2, 18-3 |
| 6 | Vì sao nên giao posting list ngắn nhất trước? | video 18-4 |

---
## Đề bài

Cải thiện một hệ thống IR *"khá tệ"*: xây inverted index, boolean retrieval,
tf-idf, và cosine similarity — trên tuyển tập 60 truyện của **H. Rider
Haggard**.

## Bốn phần — làm đúng thứ tự

| # | Hàm | Nội dung |
|---|---|---|
| **1** | `index()`, `get_posting()` | inverted index: từ → tập doc ID |
| **2** | `boolean_retrieve()` | doc chứa **tất cả** từ query (chỉ AND) |
| **3** | `compute_tfidf()`, `get_tfidf()` | trọng số tf-idf cho mọi cặp (từ, doc) |
| **4** | `rank_retrieve()` | thay Jaccard bằng cosine similarity |

Đề bài: *"chúng tôi khuyên bạn làm theo thứ tự đó, vì chúng xây trên nhau."*

## Công thức

**Document (ltc):**
```
w(t,d) = (1 + log₁₀ tf(t,d)) × log₁₀(N / df(t))
```

**Query (lnn) — CHÚ Ý:**
```
w(t,q) = 1 + log₁₀ tf(t,q)        ⬅ KHÔNG có idf
```

**Điểm:**
```
score(q,d) = Σ_t  w(t,q) × w(t,d) / ‖d‖
```

> Đề bài nói thẳng: *"khi tính w(t,q) thì **đừng** bao gồm thành phần idf.
> Tức là w(t,q) = 1 + log₁₀ tf(t,q)."* Và: *"lời giải tham chiếu dùng trọng
> số ltc.lnn."*

**Đây là chi tiết dễ bỏ sót nhất của cả bài.** Nếu bạn nhân idf vào query,
thứ tự xếp hạng có thể vẫn đúng nhưng giá trị sẽ lệch khỏi `solutions.txt`.
Test `test_query_weight_excludes_idf` bắt đúng lỗi này.

## Ngưỡng đạt

Khớp `data/solutions.txt` ở cả 4 phần, dung sai `1e-4`:

```
#1 inverted index   : ✅
#2 boolean retrieval: 5/5 query đúng
#3 tf-idf           : 5/5 query đúng
#4 cosine similarity: 5/5 query đúng
```

## Chạy

```bash
make pa7
# hoặc
python3 evaluate.py                        # chấm 4 phần trên 5 query dev
python3 evaluate.py "zulu king"            # query tự do
python3 evaluate.py --jaccard "zulu king"  # baseline Jaccard để đối chiếu
pytest tests -q

python3 fetch_gutenberg.py --download      # tải văn bản Haggard thật
python3 make_solutions.py                  # sinh lại đáp án cho corpus mới
```

## Query dev (nguyên văn từ đề)

```
separation of church and state
priestess ritual sacrifice
demon versus man
african marriage queen
zulu king
```

## Vì sao Jaccard tệ

Hệ thống hiện tại xếp hạng bằng hệ số Jaccard. Video `[7-2]/2` giải thích ba
vấn đề:

1. **Không tính tần suất** — từ xuất hiện 1 lần hay 50 lần đều như nhau.
2. **Không tính độ hiếm** — `the` và `zulu` được coi quan trọng ngang nhau.
   Chính idf sửa điều này.
3. **Phạt document dài thô bạo** — mẫu số là kích thước hợp của hai tập.

Chạy cả hai và so sánh — ghi kết quả vào bảng trong `NOTES.md`.

## Bẫy thường gặp

| Bẫy | Biểu hiện | Cách sửa |
|---|---|---|
| Nhân idf vào query | giá trị lệch có hệ thống | ltc.**lnn** — query không có idf |
| `log10(0)` | `math domain error` | chỉ tính tf-idf khi `tf > 0` |
| Quên chuẩn hoá `‖d‖` | score > 1, doc dài luôn thắng | chia cho độ dài vector doc |
| Duyệt cả 60 doc mỗi từ | chậm | dùng posting list |
| Posting list có trùng lặp | boolean sai | dùng `set`, không dùng `list` |
| Giao posting list sai thứ tự | chậm (không sai) | giao từ list ngắn nhất trước |

## Kiến thức liên quan

- Video: `[7-1]` (5 bài), `[7-2]` — đặc biệt bài *Calculating TF-IDF Cosine
  Scores* (đề bài chỉ đích danh **slide 5** của bài này cho công thức, và
  **slide 2–3** cho ký hiệu SMART `ltc.lnn`)
- Slide: `Other/Slide/Week 7/[1]ir-1-public.pdf`, `[2]ir-2-public.pdf`
- Sách: MR+S chương 1, mục 2.4, chương 6, một phần chương 8
