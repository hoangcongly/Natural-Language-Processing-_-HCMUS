# PA2 — Autocorrect

> **Tuần 2** · Language Modeling + Noisy Channel · [đề gốc](../../Other/Assignment/Week%202/Assignment%20Details.htm)

## 📅 Lộ trình học — Tuần 2

| | |
|---|---|
| **Đồ án** | PA2 Autocorrect |
| **Đề bài gốc** | `Other/Assignment/Week 2/Assignment Details.htm` |
| **Video** | 12 bài, tổng **118 phút** (★ bắt buộc: 50′ · ★+◆: 86′) |
| **Slide tổng hợp** | `Other/Slide/Week 2/` |
| **Thư mục bài giảng** | `[2-1]Week 2 - Language Modeling` · `[2-2]Week 2 - Spelling Correction` |

### Bước 1 — Xem video

★ bắt buộc cho đồ án · ◆ nền tảng, nên xem · ○ mở rộng, xem nếu còn giờ

| | # | Bài giảng | Phút | Vì sao xem |
|---|---|---|---|---|
| | | **▸ Language Modeling** | | |
| ◆ | `4-1` | Introduction to N-grams | 8:41 |  |
| ★ | `4-2` | Estimating N-gram Probabilities | 9:38 | Công thức MLE cho bigram → `LaplaceBigramLanguageModel` |
| ◆ | `4-3` | Evaluation and Perplexity | 11:09 |  |
| ★ | `4-4` | Generalization and Zeros | 5:15 | Vì sao cần smoothing — xem TRƯỚC khi cài add-one |
| ★ | `4-5` | Smoothing- Add-One | 6:30 | → `LaplaceUnigramLanguageModel` và `LaplaceBigramLanguageModel` |
| ◆ | `4-6` | Interpolation | 10:25 | Nền tảng cho backoff và interpolation |
| ○ | `4-7` | Good-Turing Smoothing | 15:35 | Bỏ qua được nếu chọn Kneser-Ney cho Custom |
| ★ | `4-8` | Kneser-Ney Smoothing | 8:59 | → `CustomLanguageModel`. **Bài quan trọng nhất tuần này.** |
| | | **▸ Spelling Correction** | | |
| ◆ | `5-1` | The Spelling Correction Task | 5:39 |  |
| ★ | `5-2` | The Noisy Channel Model of Spelling | 19:30 | Toàn bộ kiến trúc noisy channel mà `spell_correct.py` cài sẵn |
| ○ | `5-3` | Real-Word Spelling Correction | 9:19 |  |
| ○ | `5-4` | State of the Art Systems | 7:10 |  |

Mở một bài giảng (chạy từ thư mục gốc repo):

```bash
open "../../[2-1]Week 2 - Language Modeling/1. Introduction to N-grams/4 - 1 - Introduction to N-grams (8-41).mp4"
```

**Mẹo tiết kiệm thời gian:** mỗi bài có sẵn transcript `.txt` cạnh file `.mp4`.
Đọc transcript nhanh hơn xem 3–4 lần; chỉ mở video khi cần nhìn hình vẽ hoặc công thức.

```bash
# đọc transcript của một bài
cat "../../[2-1]Week 2 - Language Modeling/1. Introduction to N-grams/"*.txt
# tra một khái niệm trong toàn bộ bài giảng của khóa
grep -ril "kneser" --include="*.txt" ../..
```

### Bước 2 — Slide

Slide đi kèm từng bài giảng nằm ngay trong thư mục bài đó (`slides_*.pdf`).
Bản tổng hợp cả tuần — **dùng bản này để ôn** — ở `Other/Slide/Week 2/`:

- `[1]languagemodeling.pdf`
- `[2]spelling.pdf`

```bash
open "../../Other/Slide/Week 2/"
```

### Bước 3 — Đọc

Nguồn: `Other/Reading/Week 2/Suggested Readings.txt`

- J+M Chapter 4, N-grams
- Peter Norvig (2007) How to Write a Spelling Corrector
- J+M Section 5.9: The Noisy Channel Model for Spelling

> **Số chương theo J+M ấn bản 2** — đúng với file PDF trong `Other/Ebook/`.
> Đừng tra bằng bản 3rd edition online, số chương lệch hoàn toàn.

```bash
open "../../Other/Ebook/Speech and Language Processing"*.pdf
ls "../../Other/Reading/Week 2/"
```

### Bước 4 — Kế hoạch 7 ngày

| | |
|---|---|
| **Ngày 1-2** | Xem toàn bộ nhóm 4-x (~76 phút). Đây là tuần nặng lý thuyết nhất. |
| **Ngày 3** | Xem 5-1 và 5-2. Đọc J+M chương 4 + Norvig. |
| **Ngày 4** | Tự dẫn lại 3 công thức trên giấy: Laplace unigram, Laplace bigram, Stupid Backoff. |
| **Ngày 5** | Cài 3 model đầu. `evaluate.py` đối chiếu 0.11 / 0.13 / 0.18. |
| **Ngày 6** | Xem lại 4-8 rồi cài Kneser-Ney cho Custom. |
| **Ngày 7** | `evaluate.py --errors`. Phân loại: lỗi do edit model hay do language model? |

### Bước 5 — Tự kiểm tra

Trả lời **không nhìn tài liệu**. Đây mới là thước đo bạn đã học được gì —
pass hết TODO mà tịt mấy câu này nghĩa là bạn mới có repo xanh, chưa có kiến thức.

| | Câu hỏi | Nếu bí, xem lại |
|---|---|---|
| 1 | Vì sao add-one smoothing tệ với bigram hơn với unigram? | video 4-5; gợi ý: ma trận bigram thưa cỡ nào |
| 2 | Perplexity 100 nghĩa là gì bằng lời? | video 4-3; gợi ý: 'phân vân giữa bao nhiêu lựa chọn' |
| 3 | Vì sao Kneser-Ney hơn Good-Turing? | video 4-8; gợi ý: 'San Francisco' |
| 4 | Continuation probability đếm cái gì, khác tần suất thường ở đâu? | video 4-8 |
| 5 | Vì sao Stupid Backoff không phải phân phối xác suất hợp lệ mà vẫn dùng được? | video 4-6; J+M 4.5 |
| 6 | Trong noisy channel, phần nào là prior và phần nào là likelihood? | video 5-2 |

---
## Đề bài

Cài **language model** làm phân phối tiên nghiệm cho một bộ sửa lỗi chính tả
theo mô hình noisy channel:

```
ŵ = argmax_w  P(x|w) · P(w)
              ‾‾‾‾‾‾   ‾‾‾‾
           edit model   language model
          (đề cho sẵn)   (PHẦN CỦA BẠN)
```

Mỗi câu test có **đúng một** lỗi. Accuracy = số câu sửa đúng / tổng số câu.

## Bốn model phải cài

| Model | Công thức | Ngưỡng |
|---|---|---|
| Laplace Unigram | `(c(w)+1) / (N+V)` | **0.11** |
| Laplace Bigram | `(c(w₋₁,w)+1) / (c(w₋₁)+V)` | **0.13** |
| Stupid Backoff | bigram không smooth → `0.4 × ` unigram add-one | **0.18** |
| Custom | tự chọn (khuyến nghị: interpolated Kneser-Ney) | **≥ 0.18** |

Ngưỡng lấy nguyên văn từ đề. Đề cũng nói rõ: *"hiệu năng chúng tôi kỳ vọng
không cao lắm"* — edit model đơn giản, data ít, bài toán khó. Số thấp là
bình thường.

## Chạy

```bash
make pa2
# hoặc
python3 evaluate.py                 # cả 4 model + đối chiếu ngưỡng
python3 evaluate.py --model bigram  # chỉ một model
python3 evaluate.py --errors        # ghi câu sai vào NOTES.md
pytest tests -q                     # kiểm tra tính chất toán học
```

## Chỗ cần sửa

**Chỉ** `language_model.py` — 4 class, mỗi class 2 method `train()` / `score()`.

Các file còn lại là hạ tầng đề cho sẵn, **không sửa**:

| File | Vai trò |
|---|---|
| `holbrook.py` | đọc corpus, tách thẻ `<ERR targ=...>` |
| `edit_model.py` | P(x\|w), sinh candidate trong khoảng cách Damerau-Levenshtein 1, P(x\|x)=0.9 |
| `spell_correct.py` | argmax trên mọi vị trí × mọi candidate |
| `evaluate.py` | harness chấm điểm |

## ⚠️ Quy tắc sống còn: LOG SPACE

`score()` phải trả về **log**-xác suất. Nhân hàng nghìn xác suất nhỏ sẽ
underflow về 0 và mọi câu đều có score `-inf`. Test
`test_score_is_in_log_space` bắt đúng lỗi này.

## Bẫy thường gặp

| Bẫy | Biểu hiện | Cách sửa |
|---|---|---|
| Quên log | score nằm trong [0,1] | dùng `math.log` |
| Bigram sai mẫu số | accuracy ≈ unigram | mẫu số là `c(w₋₁)`, không phải N |
| Quên `<s>`/`</s>` | bigram đầu câu sai | `get_correct_sentence()` đã bọc sẵn |
| OOV = 0 | mọi câu `-inf` | add-one phải áp cho cả từ chưa thấy |
| Train nhầm trên câu lỗi | accuracy thấp bất thường | dùng `get_correct_sentence()` |

## Về Kneser-Ney (gợi ý cho Custom)

Trực giác: *"Francisco"* xuất hiện rất nhiều nhưng **chỉ sau "San"**.
Unigram thường đánh giá nó quá cao. Continuation probability đếm số **ngữ
cảnh khác nhau** mà từ xuất hiện, nên hạ *"Francisco"* xuống đúng mức:

```
P_cont(w) = |{v : c(v,w) > 0}| / |{(v,w) : c(v,w) > 0}|
```

Video `[2-1]/8` giảng đầy đủ. Đây là lý do KN vượt Good-Turing.

## Kiến thức liên quan

- Video: `[2-1]` (8 bài, n-gram → Kneser-Ney), `[2-2]` (4 bài, spelling)
- Slide: `Other/Slide/Week 2/[1]languagemodeling.pdf`, `[2]spelling.pdf`
- Sách: J+M chương 4 toàn bộ, mục 5.9
- Bài đọc: Norvig, *How to Write a Spelling Corrector* (`Other/Ebook/`)
