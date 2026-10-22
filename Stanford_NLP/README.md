# Stanford NLP — Bài tập lập trình

Cài đặt lại từ đầu 8 đồ án của khóa **Natural Language Processing** (Dan
Jurafsky & Chris Manning, Stanford / Coursera 2012), bằng Python 3, với hệ
thống chấm điểm tự dựng.

> **Vì sao phải dựng lại?** Khóa học đóng năm 2012. Starter code và server
> chấm điểm đã biến mất cùng Coursera cũ — chỉ còn video, slide, sách và mô
> tả đề bài. Repo này khôi phục phần còn thiếu: khung code, dữ liệu, và
> quan trọng nhất là **harness đo lường** cho từng bài.

---

## Bắt đầu trong 60 giây

```bash
cd nlp-stanford
python3 -m pip install -r requirements.txt

make status      # bảng tiến độ 8 bài
make pa1         # chạy bài đầu tiên — sẽ thấy ngay baseline và mục tiêu
make test        # 80+ unit test
```

Mọi bài **chạy được ngay từ lúc clone**: mỗi bài đã kèm dữ liệu mẫu và một
baseline hoạt động. Bạn thấy con số thật ngay từ phút đầu, rồi cải thiện nó.

---

## 8 đồ án

| # | Bài | Tuần | Bạn cài gì | Ngưỡng đạt |
|---|---|---|---|---|
| [1](pa1_spamlord/) | **Spamlord** | 1 | regex trích email / số điện thoại | FP = 0 **và** FN = 0 |
| [2](pa2_autocorrect/) | **Autocorrect** | 2 | 4 language model (Laplace → Kneser-Ney) | 0.11 / 0.13 / 0.18 / ≥0.18 |
| [3](pa3_sentiment/) | **Sentiment** | 3 | Multinomial Naive Bayes + 10-fold CV | accuracy ≈ 0.81 |
| [4](pa4_ner/) | **NER** | 4 | feature engineering cho MEMM | F1: 0.00 → ~0.88 |
| [5](pa5_pcfg/) | **PCFG** | 5 | viết grammar tay (không lập trình) | perplexity thấp, không ∞ |
| [6](pa6_cky/) | **CKY** | 6 | thuật toán CKY + unary closure + markovization | miniTest khớp chính xác; F1 ≈ 0.75 |
| [7](pa7_ir/) | **IR** | 7 | inverted index + tf-idf + cosine | khớp `solutions.txt` 4/4 |
| [8](pa8_qa/) | **Jeopardy** | 8 | relation extraction + trích câu trả lời | điểm > 0 (sai bị **trừ** điểm) |

Ngưỡng ở cột cuối **lấy nguyên văn từ đề bài gốc**, không phải ước lượng.

---

## Lộ trình học chi tiết từng tuần

Mỗi bài có một mục **📅 Lộ trình học** ở đầu README, gồm:

- **Danh sách video** đầy đủ, kèm thời lượng và đánh dấu ưu tiên
  (★ bắt buộc cho đồ án · ◆ nền tảng · ○ mở rộng), với ghi chú **video nào
  mở khoá TODO nào**
- **Lệnh `open` sẵn sàng copy** để mở đúng file video / slide / sách
- **Slide** đi kèm từng bài + bản tổng hợp cả tuần
- **Bài đọc** trích từ `Suggested Readings.txt` của chính khóa học
- **Kế hoạch 7 ngày** cụ thể
- **Câu hỏi tự kiểm tra** — thước đo thật sự, kèm chỉ dẫn xem lại video nào nếu bí

| Tuần | Chủ đề | Video | Lộ trình |
|---|---|---|---|
| **1** | Basic Text Processing · Edit Distance | 11 bài · 95′ | [PA1 Spamlord](pa1_spamlord/README.md#-lộ-trình-học--tuần-1) |
| **2** | Language Modeling · Spelling Correction | 12 bài · 118′ | [PA2 Autocorrect](pa2_autocorrect/README.md#-lộ-trình-học--tuần-2) |
| **3** | Text Classification · Naive Bayes · Sentiment | 14 bài · 124′ | [PA3 Sentiment](pa3_sentiment/README.md#-lộ-trình-học--tuần-3) |
| **4** | MaxEnt · NER · Relation Extraction | 14 bài · 139′ | [PA4 NER](pa4_ner/README.md#-lộ-trình-học--tuần-4) |
| **5** | Advanced MaxEnt · POS Tagging · Parsing Intro | 10 bài · 125′ | [PA5 PCFG](pa5_pcfg/README.md#-lộ-trình-học--tuần-5) |
| **6** | Probabilistic Parsing · Lexicalized Parsing | 13 bài · 200′ | [PA6 CKY](pa6_cky/README.md#-lộ-trình-học--tuần-6) |
| **7** | Information Retrieval · Ranked Retrieval | 13 bài · 123′ | [PA7 IR](pa7_ir/README.md#-lộ-trình-học--tuần-7) |
| **8** | Semantics · Question Answering · Summarization | 14 bài · 89′ | [PA8 Jeopardy](pa8_qa/README.md#-lộ-trình-học--tuần-8) |

**Tổng: 101 bài giảng, 16,9 giờ video.**

| Xem tới mức nào | Thời lượng | Đủ để |
|---|---|---|
| Chỉ ★ | **6,5 giờ** | làm được hết 8 đồ án |
| ★ + ◆ | **11,2 giờ** | hiểu đủ để trả lời câu hỏi tự kiểm tra |
| Tất cả | **16,9 giờ** | học trọn khóa |

### Đọc transcript hay xem video?

Tôi đã đo trên chính tài liệu này: **94 bài giảng có đủ cả slide và transcript,
tổng cộng 42.594 từ trên slide so với 155.800 từ được nói — tỉ lệ 3,7×**
(trung vị 3,8×, cao nhất 18,6×).

Nhưng con số đó chưa nói lên gì, vì nói vốn dài dòng hơn viết. Điều đáng kể
hơn là **phần nào của slide trích được ra chữ**. Ví dụ bài `19-7 Calculating
TF-IDF Cosine Scores` — bài ★ then chốt của PA7 — toàn bộ chữ trên 7 slide là:

```
slide 2: "tf-idf weighting has many variants"        ← bảng là ẢNH
slide 5: "Computing cosine scores"                   ← thuật toán là ẢNH
slide 6: "Represent the query as a weighted tf-idf vector..."
```

Còn lời giảng thì nói rõ **lý do** — thứ quyết định việc bạn cài đúng hay sai:

> *"...you've already put in an IDF factor for the same words in the query,
> cause remember that you're only going to get non-zero scores for words that
> occur in both the query and the document."*

Đó chính là câu trả lời cho câu hỏi tự kiểm tra số 1 của Tuần 7, và nó
**không có trên slide**.

**Kết luận thực dụng:**

| Cách | Đánh giá |
|---|---|
| Chỉ đọc slide | ❌ mất phần lý do — slide khóa này chủ yếu là giàn giáo hình ảnh |
| Đọc transcript + liếc slide | ✅ nhanh gấp ~3 lần xem video, giữ được gần hết nội dung |
| Xem video | ✅ bắt buộc với các bài **chạy tay ví dụ** (xem bên dưới) |
| Slide + sách giáo trình | ✅ đầy đủ, nhưng chậm hơn cả xem video |

**Các bài BẮT BUỘC xem video** (transcript rỗng hoặc nội dung là thao tác trực quan):

| Bài | Vấn đề |
|---|---|
| `6-4`, `6-6`, `6-9`, `7-3` (Tuần 3) | transcript chỉ 3 byte — **hỏng từ bản gốc** |
| `6-6` Multinomial NB Worked Example | vừa mất transcript, vừa là ví dụ tính tay |
| `15-4` CKY Example (Tuần 6) | nội dung là thứ tự điền chart; **slide PDF cũng hỏng, dùng bản `.pptx`** |
| `14-1` Instructor Chat (Tuần 5) | không có transcript (bài phụ, bỏ qua được) |

---

## Cấu trúc repo

```
nlp-stanford/
├── common/              thư viện dùng chung — xây ở Tuần 1, dùng suốt 8 tuần
│   ├── metrics.py         P/R/F1, accuracy, perplexity, ma trận nhầm lẫn
│   ├── tokenize.py        Penn Treebank tokenizer, sentence segmenter
│   ├── edit_distance.py   min edit distance + backtrace, Damerau, edits1
│   ├── corpus.py          đọc file, chia fold cross-validation
│   └── experiment.py      nhật ký thí nghiệm TỰ ĐỘNG (xem bên dưới)
│
├── pa1_spamlord/ ... pa8_qa/
│   ├── README.md          đề bài, ngưỡng, bẫy, kiến thức liên quan
│   ├── NOTES.md           nhật ký thí nghiệm + error analysis (bạn điền)
│   ├── evaluate.py        harness chấm điểm — thay autograder đã chết
│   ├── data/
│   │   └── README.md      cách lấy dữ liệu thật
│   ├── tests/             unit test
│   └── *.py               nơi bạn viết code
│
├── reports/TEMPLATE.md    mẫu báo cáo 1-2 trang mỗi bài
├── tools/status.py        bảng tiến độ
└── Makefile
```

---

## Năm quy tắc "làm bài bản"

Không còn autograder, nên kỷ luật phải do bạn tự áp. Repo này được thiết kế
để **ép** bạn tuân thủ 5 quy tắc sau.

### 1. Xem hết video trước khi mở editor

Video → slide → sách → rồi mới code. `README.md` của mỗi bài liệt kê chính
xác video/slide/chương sách tương ứng.

### 2. Viết harness đo lường TRƯỚC khi viết thuật toán

Đã làm sẵn cho bạn: mỗi bài có `evaluate.py` chạy được ngay trên một baseline
ngu ngốc và in ra con số. Bạn biết mình đứng ở đâu trước khi viết dòng đầu tiên.

```
$ make pa1
P=87.50%  R=53.85%  F1=66.67%   (tp=7 fp=1 fn=6)
❌ CHƯA ĐẠT — còn 1 false positive, 6 false negative.
```

### 3. Mọi con số phải tái tạo được

Một lệnh `make pa3` phải ra đúng con số bạn ghi trong báo cáo. Không có
"tôi nhớ là khoảng 0.8".

### 4. Error analysis là bắt buộc

Mỗi bài, chạy `evaluate.py --errors`: 20 lỗi được ghi thẳng vào `NOTES.md`
kèm mẫu phân loại. Phần đọc và phân loại **bạn phải tự làm** — đó là phần
không tự động hoá được, và là phần có giá trị nhất.

### 5. Ghi delta từng thay đổi

```python
from common.experiment import ExperimentLog

log = ExperimentLog("pa3_sentiment")
log.record("NB + add-1", accuracy=0.812)
log.record("+ binarized counts", accuracy=0.831)   # tự tính Δ=+0.019
```

Bảng markdown được append thẳng vào `NOTES.md`. Bạn không phải gõ tay, nên
không có cớ bỏ qua.

---

## Quy tắc về thư viện

**Chỉ `stdlib` + `numpy`** cho phần cốt lõi.

Không dùng `nltk` / `sklearn` / `spacy` để cài thuật toán — mục đích của
khóa học là tự cài. Dùng chúng để **đối chiếu** kết quả, nhưng chỉ **sau
khi** bạn đã tự làm xong.

Python **3** (đề gốc viết cho Python 2.6 / Java 6 — đừng cố chạy Python 2).

---

## Về dữ liệu

Mỗi bài kèm **dữ liệu mẫu** để chạy được ngay. Đây không phải data gốc của
Stanford — nó đã mất cùng Coursera. Data mẫu được thiết kế có chủ đích để
tái hiện đúng bài học của từng bài:

| Bài | Data mẫu được thiết kế thế nào |
|---|---|
| PA3 | từ cảm xúc xuất hiện ở **cả hai lớp**, chỉ khác tần suất → cài đúng cho ~0.80, sát con số thật 0.81 |
| PA4 | kho tên train/test **rời nhau hoàn toàn** → baseline cho F1 = **0%**, buộc bạn phải khái quát hoá |
| PA6 | PP gắn được vào cả NP lẫn VP → nhập nhằng thật, không phải đồ chơi |
| PA8 | 2 trang **không có Infobox**; có bẫy trang của chính người vợ |

> Tôi đã cố ý **không** làm data dễ. Bản PA3 đầu tiên cho 100% accuracy —
> vô dụng, vì bạn sẽ tưởng mình làm đúng trong khi bài toán quá dễ.

`data/README.md` của mỗi bài chỉ rõ cách lấy **data thật**:

| Bài | Nguồn công khai |
|---|---|
| PA3 | Cornell polarity dataset v2.0 (Pang & Lee) — chính là `imdb1` |
| PA6 | MASC từ `anc.org/MASC` |
| PA7 | Project Gutenberg — có sẵn script `fetch_gutenberg.py` |
| PA2 | Birkbeck spelling error corpus + `count_1edit.txt` của Norvig |
| PA4 | CoNLL-2003 / CoNLL-2002 / WikiNER |
| PA8 | Wikipedia dump + Google/Bing Search API |

---

## ⚠️ Một xung đột cần biết: PA5 và PA6

`pa5_pcfg/pcfg_tool.py` chứa **một CKY parser hoàn chỉnh** — nó thay thế
`pcfg.jar` đã mất. Nhưng PA6 yêu cầu bạn **tự viết CKY từ đầu**.

Bản gốc dùng file `.jar` biên dịch sẵn nên không đọc được mã nguồn. Bản
Python thì đọc được. Hai lựa chọn:

| | Cách làm |
|---|---|
| **A — khuyến nghị** | Làm **PA6 trước PA5**. Tự viết CKY, rồi quay lại dùng `pcfg_tool.py` như một công cụ. |
| **B** | Làm đúng thứ tự nhưng **tuyệt đối không mở** `pcfg_tool.py`. Chỉ gọi qua dòng lệnh. |

---


## Mẹo: dùng transcript thay vì xem video

Mỗi bài giảng có cả `.mp4`, `.srt` và `.txt`. Đọc transcript nhanh hơn xem
3–4 lần; chỉ mở video khi cần nhìn hình vẽ hoặc công thức.

```bash
cd ~/Downloads/Coursera
grep -ril "kneser" --include="*.txt" .      # tra khái niệm trong toàn bộ bài giảng
```

---

## Sau khi xong 8 bài

Khóa này dừng ở 2012 — trước kỷ nguyên neural. Để đi tiếp:

1. Đọc **J+M ấn bản 3** (miễn phí online): embeddings, RNN/LSTM, Transformer, seq2seq.
2. **Làm lại PA3 và PA4 bằng neural**, so sánh trực tiếp với kết quả
   count-based của chính bạn. Đây là bài học giá trị nhất mà khóa cũ này
   mang lại — bạn có baseline do chính mình xây để đối chiếu.
3. Stanford CS224N bản hiện đại.

---

## Nguồn

- Dan Jurafsky & Chris Manning, *Natural Language Processing*, Coursera 2012
- Jurafsky & Martin, *Speech and Language Processing*, 2nd ed.
- Manning, Raghavan & Schütze, *Introduction to Information Retrieval*
- PA5 phỏng theo bài tập của Jason Eisner & Noah Smith
- PA3 dựa trên Pang, Lee & Vaithyanathan (2002)
