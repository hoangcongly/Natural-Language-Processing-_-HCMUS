# PA6 — Cài đặt CKY Parser

> **Tuần 6** · Probabilistic Parsing · [đề gốc](../../Other/Assignment/Week%206/Assignment%20Details.htm)

## 📅 Lộ trình học — Tuần 6

| | |
|---|---|
| **Đồ án** | PA6 CKY |
| **Đề bài gốc** | `Other/Assignment/Week 6/Assignment Details.htm` |
| **Video** | 13 bài, tổng **200 phút** (★ bắt buộc: 92′ · ★+◆: 120′) |
| **Slide tổng hợp** | `Other/Slide/Week 6/` |
| **Thư mục bài giảng** | `[6-1]Week 6 - Probabilistic Parsing` · `[6-2]Week 6 - Lexicalized Parsing` · `[6-3]Week 6 - Dependency Parsing (Optional)` |

> ### ⚠️ Slide PDF của bài `15-4 CKY Example` bị hỏng
>
> File `[6-1]Week 6 - Probabilistic Parsing/4. CKY Example/slides_Parsing-07-CKY-example.pdf`
> lỗi cấu trúc, không mở được. **Bản `.pptx` cùng thư mục vẫn tốt** — dùng nó:
>
> ```bash
> open "../../[6-1]Week 6 - Probabilistic Parsing/4. CKY Example/slides_Parsing-07-CKY-example.pptx"
> ```
>
> Đây là bài ★ quan trọng nhất cho TODO #1: Manning chạy tay từng ô chart.
> Transcript (16 KB) còn nguyên, nhưng bài này **nên xem video** — nội dung
> chính là thứ tự điền chart, thứ mà lời nói một mình không truyền tải hết.

### Bước 1 — Xem video

★ bắt buộc cho đồ án · ◆ nền tảng, nên xem · ○ mở rộng, xem nếu còn giờ

| | # | Bài giảng | Phút | Vì sao xem |
|---|---|---|---|---|
| | | **▸ Probabilistic Parsing** | | |
| ★ | `15-1` | CFGs and PCFGs | 15:29 | Định nghĩa PCFG |
| ★ | `15-2` | Grammar Transforms | 12:05 | Nhị phân hoá → `TreeAnnotations.binarize_tree()` |
| ★ | `15-3` | CKY Parsing | 23:25 | **Thuật toán CKY** → TODO #1. Xem 2 lần. |
| ★ | `15-4` | CKY Example | 21:56 | **Ví dụ chạy tay từng ô chart.** Vẽ lại ra giấy cho miniTest. |
| ★ | `15-5` | Constituency Parser Evaluation | 9:45 | Labeled F1 → cách `evaluate.py` chấm |
| | | **▸ Lexicalized Parsing** | | |
| ◆ | `16-1` | Lexicalization of PCFGs | 7:03 |  |
| ○ | `16-2` | Charniak-_s Model | 18:23 |  |
| ★ | `16-3` | PCFG Independence Assumptions | 9:44 | **Vì sao parent annotation giúp** → TODO #3 |
| ◆ | `16-4` | The Return of Unlexicalized PCFGs | 20:53 |  |
| ○ | `16-5` | Latent Variable PCFGs | 12:07 |  |
| | | **▸ Dependency Parsing (Optional)** | | |
| ○ | `17-1` | Dependency Parsing Introduction | 10:25 |  |
| ○ | `17-2` | Greedy Transition-Based Parsing | 31:05 |  |
| ○ | `17-3` | Dependencies Encode Relational Structure | 7:20 |  |

Mở một bài giảng (chạy từ thư mục gốc repo):

```bash
open "../../[6-1]Week 6 - Probabilistic Parsing/1. CFGs and PCFGs/15 - 1 - CFGs and PCFGs (15-29).mp4"
```

**Mẹo tiết kiệm thời gian:** mỗi bài có sẵn transcript `.txt` cạnh file `.mp4`.
Đọc transcript nhanh hơn xem 3–4 lần; chỉ mở video khi cần nhìn hình vẽ hoặc công thức.

```bash
# đọc transcript của một bài
cat "../../[6-1]Week 6 - Probabilistic Parsing/1. CFGs and PCFGs/"*.txt
# tra một khái niệm trong toàn bộ bài giảng của khóa
grep -ril "kneser" --include="*.txt" ../..
```

### Bước 2 — Slide

Slide đi kèm từng bài giảng nằm ngay trong thư mục bài đó (`slides_*.pdf`).
Bản tổng hợp cả tuần — **dùng bản này để ôn** — ở `Other/Slide/Week 6/`:

- `[1]Parsing-Probabilistic.pdf`
- `[2]Parsing-Lexicalization.pdf`
- `[3]Parsing-Dependency.pdf`

```bash
open "../../Other/Slide/Week 6/"
```

### Bước 3 — Đọc

Nguồn: `Other/Reading/Week 6/Suggested Readings.txt`

- J+M, Chapters 13-14 (Syntactic Parsing, and Statistical Parsing)

> **Số chương theo J+M ấn bản 2** — đúng với file PDF trong `Other/Ebook/`.
> Đừng tra bằng bản 3rd edition online, số chương lệch hoàn toàn.

```bash
open "../../Other/Ebook/Speech and Language Processing"*.pdf
ls "../../Other/Reading/Week 6/"
```

### Bước 4 — Kế hoạch 7 ngày

| | |
|---|---|
| **Ngày 1-2** | Xem nhóm 15-x (~83 phút). **15-3 và 15-4 xem hai lần, có giấy bút.** |
| **Ngày 3** | Vẽ tay chart CKY cho câu miniTest: `the cat saw the dog with a telescope`. 8 từ = bảng 8×8. |
| **Ngày 4-5** | Cài TODO #1 và #2. Mục tiêu duy nhất: miniTest khớp CHÍNH XÁC. |
| **Ngày 6** | Chạy MASC. Tối ưu hiệu năng theo checklist trong NOTES.md. |
| **Ngày 7** | Xem 16-3 rồi cài TODO #3 (markovization). Error analysis PP-attachment. |

### Bước 5 — Tự kiểm tra

Trả lời **không nhìn tài liệu**. Đây mới là thước đo bạn đã học được gì —
pass hết TODO mà tịt mấy câu này nghĩa là bạn mới có repo xanh, chưa có kiến thức.

| | Câu hỏi | Nếu bí, xem lại |
|---|---|---|
| 1 | Vì sao unary closure phải LẶP đến điểm bất động? | video 15-3; gợi ý: chuỗi ROOT→S→VP |
| 2 | Vì sao grammar phải nhị phân hoá trước khi chạy CKY? | video 15-2 |
| 3 | CKY có độ phức tạp bao nhiêu theo độ dài câu n? | video 15-3 |
| 4 | Vì sao NP^S và NP^VP có phân phối khác nhau? | video 16-3 |
| 5 | Vì sao markovization KHÔNG giúp trên treebank tổng hợp? | data/README.md; gợi ý: giả định độc lập |
| 6 | Labeled F1 bỏ qua POS tag — hệ quả của việc đó là gì? | video 15-5; xem kết quả `--baseline` trên miniTest |

---
## Đề bài

Xây parser xác suất bằng cách cài **thuật toán CKY**, thay cho
`BaselineParser` mà đề gọi là *"thực sự khá tệ"*.

Baseline hoạt động thế này: gán mỗi từ tag khả dĩ nhất (unigram tagger), tìm
chuỗi tag đó trong tập train, khớp thì trả về cây train tương ứng, không
khớp thì dựng cây phân nhánh phải với nhãn chọn theo độ dài span.

> *"Nếu nghe có vẻ là một cách parse kỳ quặc (và tệ hại), thì đúng là vậy,
> và bạn sẽ đưa ra giải pháp tốt hơn."*

## Ba chỗ TODO

Đề bài: *"Tổng cộng chỉ có 3 chỗ trong code bạn phải tự điền."*

| # | Vị trí | Nội dung |
|---|---|---|
| **1** | `cky_parser.py` → `get_best_parse()` | thuật toán CKY + truy vết |
| **2** | `cky_parser.py` → `apply_unary_closure()` | đóng chuỗi unary trong một ô |
| **3** | `tree_annotations.py` → `vertical_markovize()` | parent annotation (`NP^S`) |

## Ngưỡng đạt

| Mốc | Yêu cầu |
|---|---|
| miniTest | **khớp CHÍNH XÁC** cây gold |
| MASC (data thật) | **F1 ≈ 0.75** |
| MASC (data mẫu repo) | **F1 ≈ 0.89** |
| Tốc độ | câu ≥ 20 từ chạy được trong thời gian hợp lý |

## Chạy

```bash
make pa6
# hoặc — THEO ĐÚNG THỨ TỰ NÀY
python3 evaluate.py --data miniTest            # 1. phải khớp chính xác
python3 evaluate.py --data masc                # 2. treebank
python3 evaluate.py --data masc --markov 2     # 3. bật parent annotation
python3 evaluate.py --data masc --baseline     # để đối chiếu
python3 evaluate.py --data masc --errors       # ghi lỗi vào NOTES.md
pytest tests -q
```

## ⚠️ Quy trình bắt buộc: miniTest TRƯỚC

Đề nhấn mạnh điều này, và nó đúng. miniTest chỉ có **3 câu train + 1 câu
test**, đủ nhỏ để bạn vẽ chart ra giấy khi debug. Nó được thiết kế để có
đúng một nhập nhằng PP-attachment:

```
train:  the dog saw the cat with a telescope     ← PP gắn vào VP
        a man ate the fish with a fork           ← PP gắn vào NP
test:   the cat saw the dog with a telescope
```

Đừng động vào MASC trước khi miniTest khớp chính xác.

## Thuật toán CKY

Chart là bảng tam giác trên: `score[i][j][X]` = log-prob cao nhất của cây
gốc `X` phủ đúng các từ `i..j-1`.

```
1. KHỞI TẠO — span độ dài 1
   với mỗi vị trí i, mỗi tag khả dĩ của words[i]:
       score[i][i+1][tag] = lexicon.score_tagging(word, tag)
   áp dụng unary closure

2. QUY HOẠCH ĐỘNG — span từ 2 đến n
   với mỗi span, mỗi điểm bắt đầu, mỗi điểm chia k:
       với mỗi B ở ô trái, mỗi luật A -> B C có C ở ô phải:
           score = score_B + score_C + logP(A -> B C)
   áp dụng unary closure

3. TRUY VẾT
   dựng cây từ backpointer, bắt đầu từ ROOT ở ô [0][n]
   gọi TreeAnnotations.unannotate_tree() để gỡ @ và ^
```

## Bẫy lớn nhất: unary closure

Grammar có chuỗi như `ROOT -> S -> VP -> VB`. **Một lượt chỉ bắt được một
bậc.** Phải lặp đến điểm bất động.

Bỏ qua bước này → không parse được cây có chuỗi unary.
Cài sai (không lặp) → bỏ lỡ chuỗi unary dài, F1 thấp không rõ lý do.

Test `test_unary_chains_are_closed` bắt đúng lỗi này.

## Hiệu năng

Đề: Java ~5s cho câu 20 từ; Python chậm hơn đáng kể — đã lường trước.

Tối ưu theo thứ tự hiệu quả:

1. **Duyệt theo LUẬT, đừng duyệt theo cặp ký hiệu.**
   ```python
   # ❌ O(|states|²) — sẽ không chạy nổi
   for b in grammar.states:
       for c in grammar.states: ...

   # ✅ chỉ duyệt luật thực sự tồn tại
   for b in left_cell:
       for rule in grammar.get_binary_rules_by_left_child(b):
           if rule.right_child in right_cell: ...
   ```
2. Bỏ qua sớm nếu ô trái hoặc ô phải rỗng.
3. `dict` thưa cho mỗi ô, không dùng mảng đặc kích thước `|states|`.

## Nhị phân hoá

Đề nói: *"hãy chạy thử vài cây qua quá trình nhị phân hoá để hiểu chuyện gì
đang xảy ra."* Làm thật:

```bash
python3 -c "
from trees import read_tree, render
from tree_annotations import TreeAnnotations as TA
t = read_tree('(ROOT (S (NP (DT a) (JJ big) (NN cat)) (VP (VBD sat))))')
print(render(TA.binarize_tree(t)))
"
```

Bản nhị phân hoá cho sẵn **không khái quát hoá grammar chút nào** — ký hiệu
`@S->_NP` ghi nhớ chính xác chuỗi con đã thấy. Đó là chủ ý.

## Về vertical markovization

Parent annotation đổi `NP` thành `NP^S` (NP chủ ngữ) hay `NP^VP` (NP tân
ngữ). Lý do nó giúp — video `[6-2]/3`:

> PCFG giả định mỗi luật độc lập với ngữ cảnh. Giả định đó **sai**. NP chủ
> ngữ hay là đại từ; NP tân ngữ dài hơn và hay có bổ ngữ. Parent annotation
> phá bỏ giả định độc lập bằng cách đưa cha vào nhãn.

**Lưu ý trung thực:** trên data mẫu trong repo, markovization **không** cho
+2% như đề hứa — vì treebank tổng hợp được sinh ra từ chính một PCFG nên
thoả mãn giả định độc lập hoàn hảo, không có gì để khai thác. Chi tiết trong
`data/README.md`. Vẫn cài nó (TODO #3), rồi chạy trên MASC thật để thấy hiệu
ứng.

## Một lưu ý về cách đo

F1 tính trên **thành phần cú pháp** `(start, end, label)`, bỏ qua POS tag —
đúng quy ước EVALB. Hệ quả: hai cây có **cùng cấu trúc nhưng khác từ** vẫn
cho F1 = 100%. Bạn sẽ thấy điều này khi chạy `--baseline` trên miniTest.
Vì vậy miniTest dùng tiêu chí **khớp chính xác chuỗi**, không dùng F1.

## Kiến thức liên quan

- Video: `[6-1]` (5 bài — đặc biệt bài 3 *CKY Parsing* và bài 4 *CKY Example*),
  `[6-2]` (5 bài, Lexicalized Parsing), `[6-3]` Dependency Parsing (tuỳ chọn)
- Slide: `Other/Slide/Week 6/[1]Parsing-Probabilistic.pdf`, `[2]Parsing-Lexicalization.pdf`
- Sách: J+M chương 13–14
