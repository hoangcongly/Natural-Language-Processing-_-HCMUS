# PA1 — Spamlord

> **Tuần 1** · Regular Expressions · [đề gốc](../../Other/Assignment/Week%201/Assignment%20Details.htm)

## 📅 Lộ trình học — Tuần 1

| | |
|---|---|
| **Đồ án** | PA1 Spamlord |
| **Đề bài gốc** | `Other/Assignment/Week 1/Assignment Details.htm` |
| **Video** | 11 bài, tổng **95 phút** (★ bắt buộc: 17′ · ★+◆: 68′) |
| **Slide tổng hợp** | `Other/Slide/Week 1/` |
| **Thư mục bài giảng** | `[1-1]Week 1 - Course Introduction` · `[1-2]Week 1 - Basic Text Processing` · `[1-3]Week 1 - Edit Distance` |

### Bước 1 — Xem video

★ bắt buộc cho đồ án · ◆ nền tảng, nên xem · ○ mở rộng, xem nếu còn giờ

| | # | Bài giảng | Phút | Vì sao xem |
|---|---|---|---|---|
| | | **▸ Course Introduction** | | |
| ○ | `1-1` | Course Introduction | 14:11 |  |
| | | **▸ Basic Text Processing** | | |
| ★ | `2-1` | Regular Expressions | 11:25 | Cú pháp regex — nền tảng trực tiếp của EMAIL_PATTERNS / PHONE_PATTERNS |
| ★ | `2-2` | Regular Expressions in Practical NLP | 6:04 | **Xem kỹ**: đánh đổi precision/recall khi viết regex — chính là bài toán FP/FN của bạn |
| ◆ | `2-3` | Word Tokenization | 14:26 | Xây `common/tokenize.py` sau bài này |
| ◆ | `2-4` | Word Normalization and Stemming | 11:47 |  |
| ◆ | `2-5` | Sentence Segmentation | 5:31 |  |
| | | **▸ Edit Distance** | | |
| ◆ | `3-1` | Defining Minimum Edit Distance | 7:04 | Xây `common/edit_distance.py` sau các bài 3-1→3-3; PA2 và PA8 sẽ dùng lại |
| ◆ | `3-2` | Computing Minimum Edit Distance | 5:54 |  |
| ◆ | `3-3` | Backtrace for Computing Alignments | 5:55 |  |
| ○ | `3-4` | Weighted Minimum Edit Distance | 2:47 |  |
| ○ | `3-5` | Minimum Edit Distance in Computational Biology | 9:29 |  |

Mở một bài giảng (chạy từ thư mục gốc repo):

```bash
open "../../[1-1]Week 1 - Course Introduction/Course Introduction/1 - 1 - Course Introduction (14-11).mp4"
```

**Mẹo tiết kiệm thời gian:** mỗi bài có sẵn transcript `.txt` cạnh file `.mp4`.
Đọc transcript nhanh hơn xem 3–4 lần; chỉ mở video khi cần nhìn hình vẽ hoặc công thức.

```bash
# đọc transcript của một bài
cat "../../[1-1]Week 1 - Course Introduction/Course Introduction/"*.txt
# tra một khái niệm trong toàn bộ bài giảng của khóa
grep -ril "kneser" --include="*.txt" ../..
```

### Bước 2 — Slide

Slide đi kèm từng bài giảng nằm ngay trong thư mục bài đó (`slides_*.pdf`).
Bản tổng hợp cả tuần — **dùng bản này để ôn** — ở `Other/Slide/Week 1/`:

- `[1] Introduction.pdf`
- `[2] Basic Text Processing.pdf`
- `[3] Minimum Edit Distance.pdf`

```bash
open "../../Other/Slide/Week 1/"
```

### Bước 3 — Đọc

Nguồn: `Other/Reading/Week 1/Suggested Readings.txt`

- J+M Section 2.1 Regular Expressions
- J+M Section 3.9 Word and Sentence Tokenization
- MR+S Chapter 2: Term vocabulary and postings lists
- Ken Church's tutorial Unix for Poest, pages 1-19
- regular-expressions.info

> **Số chương theo J+M ấn bản 2** — đúng với file PDF trong `Other/Ebook/`.
> Đừng tra bằng bản 3rd edition online, số chương lệch hoàn toàn.

```bash
open "../../Other/Ebook/Speech and Language Processing"*.pdf
ls "../../Other/Reading/Week 1/"
```

### Bước 4 — Kế hoạch 7 ngày

| | |
|---|---|
| **Ngày 1-2** | Xem video ★ và ◆ (~95 phút). Đọc J+M 2.1 và 3.9. |
| **Ngày 3** | Xây `common/tokenize.py` + `common/edit_distance.py`. Chạy `pytest tests -q` ở thư mục gốc — 18 test phải xanh. |
| **Ngày 4-5** | PA1: `pytest tests -q` xem 5 test xfail. Mỗi lần làm 1 test pass, chạy `evaluate.py` kiểm tra không sinh FP mới. |
| **Ngày 6** | Đưa FP và FN về 0. Ghi bảng pattern vào NOTES.md. |
| **Ngày 7** | `evaluate.py --log` → error analysis. Viết báo cáo. |

### Bước 5 — Tự kiểm tra

Trả lời **không nhìn tài liệu**. Đây mới là thước đo bạn đã học được gì —
pass hết TODO mà tịt mấy câu này nghĩa là bạn mới có repo xanh, chưa có kiến thức.

| | Câu hỏi | Nếu bí, xem lại |
|---|---|---|
| 1 | Vì sao không nên gộp tất cả vào một regex khổng lồ? | video 2-2, và mục 'Bẫy' trong README này |
| 2 | Regex của bạn phân biệt `650-723-0293` với `1992-1996 2001` bằng cách nào? | tự trả lời từ code của mình |
| 3 | Tokenizer Penn Treebank tách `doesn't` thành gì? Vì sao không giữ nguyên? | video 2-3, J+M 3.9 |
| 4 | Min edit distance giữa `intention` và `execution` là 5 hay 8? Phụ thuộc điều gì? | video 3-4, J+M 3.11 |
| 5 | Backtrace dùng để làm gì mà bản chỉ tính khoảng cách không làm được? | video 3-3 |

---
## Đề bài

Viết regular expression trích **email** và **số điện thoại** từ trang web,
kể cả khi chúng bị che giấu để chống spam bot.

Dạng chuẩn hoá bắt buộc:

| Loại | Dạng chuẩn |
|---|---|
| email | `user@example.com` (chữ thường) |
| phone | `650-555-1234` (chỉ Bắc Mỹ, bỏ `+1`) |

Các kiểu che giấu đề bài nêu đích danh:

```
jurafsky@stanford.edu
jurafsky(at)cs.stanford.edu
jurafsky at csli dot stanford dot edu
<script>obfuscate('stanford.edu','jurafsky')</script>
TEL +1-650-723-0293
Phone: (650) 723-0293
Tel (+1): 650-723-0293
TEL +1&thinsp;650&thinsp;723&thinsp;0293
```

Đề nói rõ: **test set ẩn có những kiểu khác** những gì liệt kê ở trên. Hãy
tự tìm thêm biến thể trên web.

**Không cần xử lý:** ảnh, `"first name"@cs.stanford.edu`, hay câu đố kiểu
"try the simplest address that makes sense".

## Ngưỡng đạt

**False Positives = 0 và False Negatives = 0** trên dev set.

Đây là PA duy nhất có ngưỡng tuyệt đối — vì nó là bài regex, không phải bài
thống kê. Nếu chưa về 0 nghĩa là còn kiểu che giấu bạn chưa nghĩ tới.

## Chạy

```bash
make pa1                    # từ thư mục gốc repo
# hoặc
python3 evaluate.py         # in TP / FP / FN
python3 evaluate.py --all   # không cắt bớt output
python3 evaluate.py --log   # đồng thời ghi kết quả vào NOTES.md
python3 spamlord.py         # chỉ in những gì trích được
pytest tests -q             # unit test
```

## Chỗ cần sửa

`spamlord.py` → hai list `EMAIL_PATTERNS` và `PHONE_PATTERNS`.
Mỗi phần tử là cặp `(regex đã compile, hàm chuẩn hoá match)`.

## Quy trình đề xuất

1. `pytest tests -q` — xem các test `xfail` đang chờ bạn.
2. Chọn **một** test xfail, viết pattern cho nó pass, bỏ marker `xfail`.
3. `python3 evaluate.py` — kiểm tra pattern mới **không** tạo FP mới.
4. Ghi pattern vào bảng trong `NOTES.md`.
5. Lặp lại.

**Sửa false positive trước false negative.** FP thường do một pattern quá
tham lam, và nó sẽ tiếp tục gây hại khi bạn thêm pattern mới.

## Bẫy thường gặp

| Bẫy | Biểu hiện | Cách tránh |
|---|---|---|
| Một regex làm tất | Không biết pattern nào gây FP | Nhiều regex nhỏ, mỗi cái một nhiệm vụ |
| Regex phone quá lỏng | Bắt nhầm `1992-1996 2001`, mã ZIP+4 | Yêu cầu đúng 3-3-4 chữ số, chặn `\d` hai bên |
| Quên hạ chữ thường | FN dù pattern đúng | `normalize_email()` đã làm sẵn |
| Domain rác | `webmaster@example.com` | `EMAIL_BLACKLIST` |
| Bắt cả `.DS_Store` | Kết quả lạ trên macOS | `iter_files()` đã lọc file ẩn |

## Kiến thức liên quan

- Video: `[1-2]` bài 1 (Regular Expressions), bài 2 (Regex in Practical NLP)
- Slide: `Other/Slide/Week 1/[2] Basic Text Processing.pdf`
- Sách: J+M mục 2.1
