# PA5 — Viết tay PCFG

> **Tuần 5** · Parsing Introduction · [đề gốc](../../Other/Assignment/Week%205/Assignment%20Details.htm)

## 📅 Lộ trình học — Tuần 5

| | |
|---|---|
| **Đồ án** | PA5 PCFG |
| **Đề bài gốc** | `Other/Assignment/Week 5/Assignment Details.htm` |
| **Video** | 10 bài, tổng **125 phút** (★ bắt buộc: 30′ · ★+◆: 69′) |
| **Slide tổng hợp** | `Other/Slide/Week 5/` |
| **Thư mục bài giảng** | `[5-1]Week 5 - Advanced Maximum Entropy Models` · `[5-2]Week 5 - POS Tagging` · `[5-3]Week 5 - Parsing Introduction` · `[5-4]Week 5 - Instructor Chat` |

> ⚠️ **Nhắc lại**: cân nhắc làm **PA6 trước PA5** — xem mục xung đột trong [README chính](../README.md).

### Bước 1 — Xem video

★ bắt buộc cho đồ án · ◆ nền tảng, nên xem · ○ mở rộng, xem nếu còn giờ

| | # | Bài giảng | Phút | Vì sao xem |
|---|---|---|---|---|
| | | **▸ Advanced Maximum Entropy Models** | | |
| ◆ | `11-1` | The Maximum Entropy Model Presentation | 12:14 |  |
| ◆ | `11-2` | Feature Overlap_Feature Interaction | 12:51 | Feature overlap — hữu ích cả cho PA4 nếu bạn quay lại cải tiến |
| ○ | `11-3` | Conditional Maxent Models for Classification | 4:11 |  |
| ○ | `11-4` | Smoothing_Regularization_Priors for Maxent Models | 29:24 |  |
| | | **▸ POS Tagging** | | |
| ◆ | `12-1` | An Intro to Parts of Speech and POS Tagging | 13:19 |  |
| ○ | `12-2` | Some Methods and Results on Sequence Models for POS Tagging | 13:04 |  |
| | | **▸ Parsing Introduction** | | |
| ★ | `13-1` | Syntactic Structure- Constituency vs Dependency | 8:46 | Constituency vs dependency — PA5 làm constituency |
| ★ | `13-2` | Empirical_Data-Driven Approach to Parsing | 7:11 | Vì sao cần trọng số trên luật |
| ★ | `13-3` | The Exponential Problem in Parsing | 14:30 | Nhập nhằng bùng nổ theo cấp số nhân — lý do tồn tại của S2 |
| | | **▸ Instructor Chat** | | |
| ○ | `14-1` | Instructor Chat | 9:02 |  |

Mở một bài giảng (chạy từ thư mục gốc repo):

```bash
open "../../[5-1]Week 5 - Advanced Maximum Entropy Models/1. The Maximum Entropy Model Presentation/11 - 1 - The Maximum Entropy Model Presentation (12-14).mp4"
```

**Mẹo tiết kiệm thời gian:** mỗi bài có sẵn transcript `.txt` cạnh file `.mp4`.
Đọc transcript nhanh hơn xem 3–4 lần; chỉ mở video khi cần nhìn hình vẽ hoặc công thức.

```bash
# đọc transcript của một bài
cat "../../[5-1]Week 5 - Advanced Maximum Entropy Models/1. The Maximum Entropy Model Presentation/"*.txt
# tra một khái niệm trong toàn bộ bài giảng của khóa
grep -ril "kneser" --include="*.txt" ../..
```

### Bước 2 — Slide

Slide đi kèm từng bài giảng nằm ngay trong thư mục bài đó (`slides_*.pdf`).
Bản tổng hợp cả tuần — **dùng bản này để ôn** — ở `Other/Slide/Week 5/`:

- `[1]AdvancedMaxent.pdf`
- `[2]Maxent_PosTagging.pdf`
- `[3]Parsing-Intro.pdf`

```bash
open "../../Other/Slide/Week 5/"
```

### Bước 3 — Đọc

Nguồn: `Other/Reading/Week 5/Suggested Readings.txt`

- J+M Chapter 5 Part-of-Speech Tagging (esp. pages 123-135) and Chapter 6 Hidden Markov and Maximum Entropy Models, pages 207-211
- J+M, Chapter 12 Formal Grammars of English

> **Số chương theo J+M ấn bản 2** — đúng với file PDF trong `Other/Ebook/`.
> Đừng tra bằng bản 3rd edition online, số chương lệch hoàn toàn.

```bash
open "../../Other/Ebook/Speech and Language Processing"*.pdf
ls "../../Other/Reading/Week 5/"
```

### Bước 4 — Kế hoạch 7 ngày

| | |
|---|---|
| **Ngày 1** | Xem 13-1, 13-2, 13-3 (~30 phút) — đây là phần cốt lõi cho PA5. |
| **Ngày 2** | Xem 11-1, 11-2, 12-1. Đọc J+M chương 12. |
| **Ngày 3** | `pcfg_tool.py parse` trên grammar khởi tạo. Xem câu nào rơi xuống S2. |
| **Ngày 4-5** | Mở rộng S1 theo checklist hiện tượng ngữ pháp trong NOTES.md. Sau mỗi lần thêm luật, chạy `generate -n 30`. |
| **Ngày 6** | Dò trọng số START→S1 / START→S2. Ghi bảng. |
| **Ngày 7** | `validate` lần cuối. Viết báo cáo. |

### Bước 5 — Tự kiểm tra

Trả lời **không nhìn tài liệu**. Đây mới là thước đo bạn đã học được gì —
pass hết TODO mà tịt mấy câu này nghĩa là bạn mới có repo xanh, chưa có kiến thức.

| | Câu hỏi | Nếu bí, xem lại |
|---|---|---|
| 1 | Vì sao phải có S2, dù S1 hoàn hảo đến mấy? | video 13-3 + mục 'Placing your bets' trong đề |
| 2 | Perplexity thấp nghĩa là gì? Vì sao xác suất 0 làm nó thành vô cực? | công thức trong README |
| 3 | Vì sao `goes` không được gộp chung với VerbT? | đề bài, mục 'Vocab'; gợi ý: tân ngữ |
| 4 | Constituency khác dependency thế nào? | video 13-1 |
| 5 | Nhập nhằng trong parsing bùng nổ nhanh cỡ nào theo độ dài câu? | video 13-3; số Catalan |

---
## Đề bài

Viết một **probabilistic context-free grammar** cho một tập con tiếng Anh.

> *"Khác với các bài trước, bạn sẽ không lập trình theo nghĩa thông thường.
> Thay vào đó bạn tạo PCFG dưới dạng các luật có trọng số trong file TSV."*

Hệ thống gồm **hai grammar con**:

| | Vai trò |
|---|---|
| **S1** | grammar tiếng Anh "thật" — sinh **đúng và chỉ đúng** câu hợp ngữ pháp |
| **S2** | grammar backoff — sinh **mọi** chuỗi từ, để không câu nào có xác suất 0 |

Hai luật **bắt buộc**: `START -> S1` và `START -> S2`.

## Metric: Perplexity (thấp = tốt)

```
perplexity = 2 ^ ( −Σ log₂ p(sᵢ) / Σ |sᵢ| )
```

Grammar khởi tạo trong repo cho **47.17**. Mục tiêu của bạn: kéo xuống.

**Xác suất 0 = perplexity vô cực.** Đề bài: *"Bạn sẽ bị phạt rất nặng với
xác suất gần 0."* Đó chính là lý do S2 tồn tại.

## ⚠️ Đọc trước: xung đột với PA6

`pcfg_tool.py` chứa **một CKY parser hoàn chỉnh**. PA6 yêu cầu bạn **tự
viết CKY từ đầu**.

Bản gốc dùng `pcfg.jar` (biên dịch sẵn, không đọc được mã nguồn). Tôi phải
viết lại bằng Python nên mã nguồn lộ ra. Hai lựa chọn:

| Lựa chọn | Cách làm |
|---|---|
| **A — khuyến nghị** | Làm **PA6 trước PA5**. Tự viết CKY, rồi quay lại dùng `pcfg_tool.py` như một công cụ. Không còn rủi ro. |
| **B** | Làm đúng thứ tự nhưng **tuyệt đối không mở `pcfg_tool.py`**. Chỉ gọi qua dòng lệnh. |

Đừng chọn "vừa làm PA5 vừa liếc code" — bạn sẽ mất bài học giá trị nhất của
cả khóa.

## Định dạng grammar

```
weight <TAB> parent <TAB> child1 <space> child2 ...
```

- Trọng số là **số dương bất kỳ** — công cụ tự chuẩn hoá về phân phối hợp lệ
  theo từng vế trái. Bạn không phải lo tổng bằng 1.
- Dòng bắt đầu bằng `#` là chú thích.
- Ký hiệu nào **không có luật viết lại** thì được coi là **terminal**.
- Terminal nhiều từ hợp lệ: `1 <TAB> Proper <TAB> Uther Pendragon`
- Trộn terminal và non-terminal cũng hợp lệ: `1 <TAB> PP <TAB> through the THROUGH-NN`

## Chạy

```bash
make pa5
# hoặc
python3 pcfg_tool.py parse data/dev.sen S1.gr S2.gr Vocab.gr      # perplexity
python3 pcfg_tool.py parse -t data/dev.sen *.gr                   # kèm cây
python3 pcfg_tool.py generate -n 30 *.gr                          # sinh câu
python3 pcfg_tool.py generate -t -n 10 *.gr                       # kèm cây
python3 pcfg_tool.py validate *.gr                                # kiểm vocabulary
pytest tests -q
```

## Quy trình làm

```
1. parse dev.sen           -> câu nào log-prob rất thấp = đang rơi xuống S2
2. thêm luật vào S1        -> để S1 bắt được câu đó
3. generate -n 30          -> S1 có sinh ra câu vô nghĩa không?
4. validate                -> chưa thêm từ mới chứ?
5. quay lại bước 1
```

Chỉ **sau khi** S1 phủ gần hết dev set mới bắt đầu tăng trọng số
`START -> S1`.

## Vocabulary là ĐÓNG

Bạn **được**: đổi trọng số, đổi tag của một từ, tạo tag mới, xoá luật.
Bạn **không được**: thêm từ (terminal) mới.

## Bẫy kinh điển của đề bài

Đề cảnh báo riêng một đoạn về chuyện này:

```
Guinevere has the chalice .     ← phải hợp lệ
Guinevere goes the chalice .    ← phải KHÔNG hợp lệ
```

`goes` là **nội động từ** — nó không nhận tân ngữ. Nếu bạn gộp nó vào
`VerbT` cho tiện, S1 sẽ sinh ra câu sai ngữ pháp và phí xác suất.

**Cách giải: tạo tag mới** (ví dụ `VerbI`). Đề nói thẳng: *"Đây là lý do
bạn có thể muốn phát minh ra vài tag mới."*

## "Đặt cược" — trọng số START

> *"Nếu bạn quá tự tin vào grammar tiếng Anh 'thật' (S1) và cho nó trọng số
> quá cao, bạn chấp nhận rủi ro gán xác suất rất thấp cho những câu S1 không
> sinh được. Ngược lại, nếu S2 quá nặng, bạn sẽ dự đoán tệ trên test set vì
> S2 rải xác suất quá mỏng."*

Ghi lại thí nghiệm dò trọng số vào bảng trong `NOTES.md`.

## Kiến thức liên quan

- Video: `[5-3]` Parsing Introduction (3 bài), `[6-1]/1` CFGs and PCFGs
- Slide: `Other/Slide/Week 5/[3]Parsing-Intro.pdf`
- Sách: J+M chương 12 (Formal Grammars of English)
- Nguồn gốc bài tập: Jason Eisner & Noah Smith
