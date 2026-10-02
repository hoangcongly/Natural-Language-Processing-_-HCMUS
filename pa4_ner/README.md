# PA4 — Named Entity Recognition (MEMM)

> **Tuần 4** · MaxEnt + Sequence Models · [đề gốc](../../Other/Assignment/Week%204/Assignment%20Details.htm)

## 📅 Lộ trình học — Tuần 4

| | |
|---|---|
| **Đồ án** | PA4 NER |
| **Đề bài gốc** | `Other/Assignment/Week 4/Assignment Details.htm` |
| **Video** | 14 bài, tổng **139 phút** (★ bắt buộc: 66′ · ★+◆: 92′) |
| **Slide tổng hợp** | `Other/Slide/Week 4/` |
| **Thư mục bài giảng** | `[4-1]Week 4 - Discriminative classifiers_Maximum Entropy classifiers` · `[4-2]Week 4 - Named entity recognition and Maximum Entropy Sequence Models` · `[4-3]Week 4 - Relation Extraction` |

### Bước 1 — Xem video

★ bắt buộc cho đồ án · ◆ nền tảng, nên xem · ○ mở rộng, xem nếu còn giờ

| | # | Bài giảng | Phút | Vì sao xem |
|---|---|---|---|---|
| | | **▸ Discriminative classifiers_Maximum Entropy classifiers** | | |
| ◆ | `8-1` | Generative vs. Discriminative Models | 7:49 |  |
| ★ | `8-2` | Making features from text for discriminative NLP models | 18:11 | **Bài quan trọng nhất tuần này** — trực tiếp là `compute_features()` |
| ★ | `8-3` | Feature-Based Linear Classifiers | 13:34 | Vì sao mỗi tên feature học 2 trọng số (PERSON / O) |
| ◆ | `8-4` | Building a Maxent Model- The Nuts and Bolts | 8:04 |  |
| ◆ | `8-5` | Generative vs. Discriminative models - The problem of overcounting evidence | ? |  |
| ○ | `8-6` | Maximizing the Likelihood | 10:29 |  |
| | | **▸ Named entity recognition and Maximum Entropy Sequence Models** | | |
| ◆ | `9-1` | Introduction to Information Extraction | 9:18 |  |
| ★ | `9-2` | Evaluation of Named Entity Recognition | 6:34 | Đánh giá theo SPAN chứ không theo token — lý do `extract_entities()` gom span |
| ★ | `9-3` | Sequence Models for Named Entity Recognition | 15:05 | Feature orthographic, gazetteer, word shape |
| ★ | `9-4` | Maximum Entropy Sequence Models | 13:01 | MEMM + Viterbi — `memm.py` cài đúng bài này |
| | | **▸ Relation Extraction** | | |
| ○ | `10-1` | What is Relation Extraction | 9:47 |  |
| ○ | `10-2` | Using Patterns to Extract Relations | 6:17 |  |
| ○ | `10-3` | Supervised Relation Extraction | 10:51 |  |
| ○ | `10-4` | Semi-Supervised and Unsupervised Relation Extraction | 9:53 |  |

Mở một bài giảng (chạy từ thư mục gốc repo):

```bash
open "../../[4-1]Week 4 - Discriminative classifiers_Maximum Entropy classifiers/1. Generative vs. Discriminative Models/8 - 1 - Generative vs. Discriminative Models (7-49).mp4"
```

**Mẹo tiết kiệm thời gian:** mỗi bài có sẵn transcript `.txt` cạnh file `.mp4`.
Đọc transcript nhanh hơn xem 3–4 lần; chỉ mở video khi cần nhìn hình vẽ hoặc công thức.

```bash
# đọc transcript của một bài
cat "../../[4-1]Week 4 - Discriminative classifiers_Maximum Entropy classifiers/1. Generative vs. Discriminative Models/"*.txt
# tra một khái niệm trong toàn bộ bài giảng của khóa
grep -ril "kneser" --include="*.txt" ../..
```

### Bước 2 — Slide

Slide đi kèm từng bài giảng nằm ngay trong thư mục bài đó (`slides_*.pdf`).
Bản tổng hợp cả tuần — **dùng bản này để ôn** — ở `Other/Slide/Week 4/`:

- `[1]Maximum_Entropy_Classifiers_v2.pdf`
- `[2]Information_Extraction_and_Named_Entity_Recognition_v2.pdf`
- `[3]rel.pdf`

```bash
open "../../Other/Slide/Week 4/"
```

### Bước 3 — Đọc

Nguồn: `Other/Reading/Week 4/Suggested Readings.txt`

- J+M Chapter 22: Information Extraction, pages 725-734 (=IE 761-768)
- J+M Chapter 6: Logistic Regression and MEMMs, pages 193-207 (=IE 227-245)

> **Số chương theo J+M ấn bản 2** — đúng với file PDF trong `Other/Ebook/`.
> Đừng tra bằng bản 3rd edition online, số chương lệch hoàn toàn.

```bash
open "../../Other/Ebook/Speech and Language Processing"*.pdf
ls "../../Other/Reading/Week 4/"
```

### Bước 4 — Kế hoạch 7 ngày

| | |
|---|---|
| **Ngày 1-2** | Xem nhóm 8-x (~58 phút), **đặc biệt 8-2**. |
| **Ngày 3** | Xem nhóm 9-x (~44 phút). Đọc J+M chương 6. |
| **Ngày 4** | Chạy baseline: `evaluate.py --quiet`. Thấy F1 = 0%. Hiểu VÌ SAO trước khi sửa. |
| **Ngày 5-6** | Thêm TỪNG nhóm feature một, ghi Δ F1 vào bảng ablation sau mỗi nhóm. |
| **Ngày 7** | Chạy `--greedy` so Viterbi. Error analysis. Xem nhóm 10-x (chuẩn bị cho PA8). |

### Bước 5 — Tự kiểm tra

Trả lời **không nhìn tài liệu**. Đây mới là thước đo bạn đã học được gì —
pass hết TODO mà tịt mấy câu này nghĩa là bạn mới có repo xanh, chưa có kiến thức.

| | Câu hỏi | Nếu bí, xem lại |
|---|---|---|
| 1 | Vì sao feature 'viết hoa chữ đầu' MỘT MÌNH cho F1 = 0? | thí nghiệm của bạn; gợi ý: Oakland, Google |
| 2 | Mỗi tên feature học mấy trọng số? Vì sao? | video 8-3, và README mục 'Cách feature hoạt động' |
| 3 | Khác biệt giữa generative và discriminative model là gì? | video 8-1 |
| 4 | Vì sao được nhìn mọi TỪ nhưng chỉ được nhìn NHÃN TRƯỚC ĐÓ? | video 9-4 |
| 5 | Vì sao NER phải đánh giá theo span, không theo token? | video 9-2 |
| 6 | Viterbi hơn giải mã tham lam ở điểm nào? | video 9-4; so kết quả `--greedy` của bạn |

---
## Đề bài

Xây **Maximum Entropy Markov Model (MEMM)** nhận diện **tên người** trong
văn bản tin tức.

Đề nói nguyên văn: *"chúng tôi đã cung cấp toàn bộ máy móc huấn luyện và
kiểm thử, nhưng để lại bộ feature nghèo nàn một cách thảm hại. Việc của bạn
là sửa code sinh feature."*

**Đây không phải bài cài thuật toán.** MaxEnt, Viterbi, huấn luyện — đã có
sẵn. Đây là bài về **feature engineering**, thứ mà đề gọi là *"vừa là nghệ
thuật vừa là khoa học"*.

## Ràng buộc của đề

| | |
|---|---|
| ✅ Được | nhìn **mọi từ** trong câu và vị trí tương đối của chúng |
| ❌ Không được | nhìn nhãn nào khác ngoài `previous_label` |

Lý do: mọi từ đều được **quan sát**, còn nhãn là thứ ta đang dự đoán.

## Ngưỡng đạt

Đề gốc không nêu con số tuyệt đối — nó yêu cầu **F1 tăng dần khi bạn thêm
feature**. Trên data mẫu trong repo:

| Bộ feature | F1 |
|---|---|
| baseline (3 feature) | **0.00** |
| đầy đủ (orthographic + affix + context + shape) | **~0.88** |

Baseline = 0% không phải lỗi. Đó là điểm sư phạm: `word=X` học thuộc từng
từ, mà test set toàn tên chưa từng thấy.

## Chạy

```bash
make pa4
# hoặc
python3 evaluate.py               # train + đánh giá
python3 evaluate.py --quiet       # bỏ log từng epoch
python3 evaluate.py --greedy      # so Viterbi với giải mã tham lam
python3 evaluate.py --errors      # ghi lỗi vào NOTES.md
pytest tests -q
```

## Chỗ cần sửa

**Chỉ** `FeatureFactory.compute_features()` trong `feature_factory.py`.

Các file còn lại là hạ tầng:

| File | Vai trò |
|---|---|
| `maxent.py` | MaxEnt classifier (SGD + L2) — bản Python của Java gốc |
| `memm.py` | MEMM + giải mã Viterbi |
| `conll.py` | đọc data dạng cột, gom nhãn thành span |
| `evaluate.py` | F1 trên span |

## Cách feature hoạt động

Mỗi feature là **một chuỗi** — chính là ID của nó. Với mỗi tên feature, hệ
thống học **hai** trọng số: một cho `label=PERSON`, một cho `label=O`.

Ví dụ của đề: feature `"word=Oakland"` sinh ra

```
f1 = "từ hiện tại là 'Oakland' VÀ nhãn = PERSON"   -> trọng số thấp
f2 = "từ hiện tại là 'Oakland' VÀ nhãn = O"        -> trọng số cao
```

Bạn chỉ trả về tên; phần nhân với nhãn hệ thống tự lo. Tên đặt tuỳ ý miễn
**duy nhất** — `"case=Title"` hay `"Titlecase"` đều được.

## Quy trình bắt buộc

1. Chạy baseline, ghi F1 vào bảng ablation trong `NOTES.md`.
2. Thêm **một nhóm** feature (orthographic → affix → context → shape → gazetteer).
3. Chạy lại, ghi dòng mới kèm **Δ F1**.
4. Lặp lại.

**Không nhồi hết cùng lúc.** Bạn sẽ không biết nhóm nào có tác dụng — và
trên data mẫu này, nhóm cuối thực sự làm **giảm** F1. Phát hiện đó chỉ có
được nếu bạn làm từng bước.

## Hai bài học có sẵn trong data mẫu

1. **Orthographic một mình không giúp gì** (Δ = 0). Vì `Oakland`, `Google`,
   `Congress` cũng viết hoa. Nó chỉ có giá trị khi kết hợp feature khác.
2. **Nhóm feature cuối làm F1 giảm** (0.88 → 0.84). Nhiều feature hơn ≠ tốt
   hơn. Giữ lại dòng đó trong bảng và ghi rõ lý do.

## Bẫy thường gặp

| Bẫy | Biểu hiện | Cách sửa |
|---|---|---|
| Tên feature trùng | mất thông tin âm thầm | test `test_feature_names_are_unique` |
| `IndexError` ở biên câu | crash tại position 0 | dùng sentinel `<START>`/`<END>` |
| Bỏ qua `previous_label` | Viterbi = Greedy | thêm feature kết hợp với prevLabel |
| Feature quá thưa | F1 thấp, P cao R thấp | thêm affix/shape để khái quát hoá |
| Từ đầu câu | FP nhiều | thêm feature `isFirstToken` để model tự hiệu chỉnh |

## Kiến thức liên quan

- Video: `[4-1]` (MaxEnt), `[4-2]` (NER, đặc biệt bài 2 *Evaluation of NER*
  và bài 4 *MaxEnt Sequence Models*), `[5-1]` (Advanced MaxEnt)
- Slide: `Other/Slide/Week 4/[1]Maximum_Entropy_Classifiers_v2.pdf`,
  `[2]Information_Extraction_and_Named_Entity_Recognition_v2.pdf`
- Sách: J+M chương 6 (tr.193–207), chương 22 (tr.725–734)
