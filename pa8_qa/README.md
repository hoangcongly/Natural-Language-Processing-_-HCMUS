# PA8 — Jeopardy (Question Answering)

> **Tuần 8** · Relation Extraction + QA · [đề gốc](../../Other/Assignment/Week%208/Assignment%20Details.htm)

## 📅 Lộ trình học — Tuần 8

| | |
|---|---|
| **Đồ án** | PA8 Jeopardy |
| **Đề bài gốc** | `Other/Assignment/Week 8/Assignment Details.htm` |
| **Video** | 14 bài, tổng **89 phút** (★ bắt buộc: 15′ · ★+◆: 46′) |
| **Slide tổng hợp** | `Other/Slide/Week 8/` |
| **Thư mục bài giảng** | `[8-1]Week 8 - Semantics` · `[8-2]Week 8 - Question Answering` · `[8-3]Week 8 - Summarization` |

> 🎓 Đây là tuần cuối. Sau khi xong, xem mục *'Sau khi xong 8 bài'* trong [README chính](../README.md).

### Bước 1 — Xem video

★ bắt buộc cho đồ án · ◆ nền tảng, nên xem · ○ mở rộng, xem nếu còn giờ

| | # | Bài giảng | Phút | Vì sao xem |
|---|---|---|---|---|
| | | **▸ Semantics** | | |
| ◆ | `20-1` | Word Senses and Word Relations | 11:50 |  |
| ◆ | `20-2` | WordNet and Other Online Thesauri | 6:23 |  |
| ○ | `20-3` | Word Similarity and Thesaurus Methods | 16:17 |  |
| ○ | `20-4` | Word Similarity- Distributional Similarity I | 14:07 |  |
| ○ | `20-5` | Word Similarity- Distributional Similarity II | 8:15 |  |
| | | **▸ Question Answering** | | |
| ◆ | `21-1` | What is Question Answering | 7:28 |  |
| ★ | `21-2` | Answer Types and Query Formulation | 8:47 | Answer type → Phần 2 (city / country) |
| ★ | `21-3` | Passage Retrieval and Answer Extraction | 6:38 | **Redundancy: đếm phiếu trên nhiều snippet** → chiến lược Phần 2 |
| ◆ | `21-4` | Using Knowledge in QA | 4:25 | Dùng tri thức có cấu trúc → Phần 1 Infobox |
| ○ | `21-5` | Advanced- Answering Complex Questions | 4:52 |  |
| | | **▸ Summarization** | | |
| ○ | `22-1` | Introduction to Summarization | ? |  |
| ○ | `22-2` | Generating Snippets | ? |  |
| ○ | `22-3` | Evaluating Summaries- ROUGE | ? |  |
| ○ | `22-4` | Summarizing Multiple Documents | ? |  |

Mở một bài giảng (chạy từ thư mục gốc repo):

```bash
open "../../[8-1]Week 8 - Semantics/1. Word Senses and Word Relations/20 - 1 - Word Senses and Word Relations (11-50).mp4"
```

**Mẹo tiết kiệm thời gian:** mỗi bài có sẵn transcript `.txt` cạnh file `.mp4`.
Đọc transcript nhanh hơn xem 3–4 lần; chỉ mở video khi cần nhìn hình vẽ hoặc công thức.

```bash
# đọc transcript của một bài
cat "../../[8-1]Week 8 - Semantics/1. Word Senses and Word Relations/"*.txt
# tra một khái niệm trong toàn bộ bài giảng của khóa
grep -ril "kneser" --include="*.txt" ../..
```

### Bước 2 — Slide

Slide đi kèm từng bài giảng nằm ngay trong thư mục bài đó (`slides_*.pdf`).
Bản tổng hợp cả tuần — **dùng bản này để ôn** — ở `Other/Slide/Week 8/`:

- `[1]sem.pdf`
- `[2]qa.pdf`
- `[3]summarization.pdf`

```bash
open "../../Other/Slide/Week 8/"
```

### Bước 3 — Đọc

Nguồn: `Other/Reading/Week 8/Suggested Readings.txt`

- J+M Chapter 19: start of lexical semantics (pages 611-619 = IE 645-653)
- J+M Chapter 20: Thesaurus and Distributional Similarity (pages 652-667 = IE 686-701)
- J+M Chapter 23 Factoid Question Answering (pages 778-787 = IE 812-821)
- Ferrucci et al. 2010. Building Watson: An Overview of the DeepQA Project. AI Magazine. Fall 2010. 59-79.

> **Số chương theo J+M ấn bản 2** — đúng với file PDF trong `Other/Ebook/`.
> Đừng tra bằng bản 3rd edition online, số chương lệch hoàn toàn.

```bash
open "../../Other/Ebook/Speech and Language Processing"*.pdf
ls "../../Other/Reading/Week 8/"
```

### Bước 4 — Kế hoạch 7 ngày

| | |
|---|---|
| **Ngày 1** | Xem nhóm 21-x (~32 phút) + **xem lại `[4-3]/2` từ tuần 4** (pattern Hearst). |
| **Ngày 2** | Xem nhóm 20-x. Đọc J+M chương 23 + Ferrucci *Building Watson*. |
| **Ngày 3-4** | Phần 1: cài Infobox trước (dễ hơn), rồi text pattern. Ghi từng pattern vào NOTES.md. |
| **Ngày 5** | Phần 2: đếm phiếu LOCATION + pattern `X, Y` + gazetteer. |
| **Ngày 6** | Đặt ngưỡng tin cậy cho cả 2 phần. Đo lại — điểm có tăng không? |
| **Ngày 7** | Viết báo cáo tổng kết cả khóa. Xem 22-x và 23-1 cho vui. |

### Bước 5 — Tự kiểm tra

Trả lời **không nhìn tài liệu**. Đây mới là thước đo bạn đã học được gì —
pass hết TODO mà tịt mấy câu này nghĩa là bạn mới có repo xanh, chưa có kiến thức.

| | Câu hỏi | Nếu bí, xem lại |
|---|---|---|
| 1 | Vì sao trả 'No Answer' đôi khi tốt hơn đoán? | thang điểm +1/-1/0 trong README |
| 2 | Pattern Hearst hoạt động dựa trên giả định gì? Khi nào nó sai? | video 10-2 (tuần 4) |
| 3 | Redundancy giúp gì cho QA? | video 21-3; gợi ý: 10 snippet cùng nói một điều |
| 4 | Infobox và text pattern — cái nào precision cao hơn? Vì sao? | kết quả của chính bạn |
| 5 | Vì sao phải loại trang của chính người vợ? | data/README.md; bẫy Maria Shriver |
| 6 | Watson dùng bao nhiêu nguồn bằng chứng song song? Ý tưởng chung là gì? | Ferrucci 2010, Other/Reading/Week 8 |

---
## Đề bài

> *"Bạn có làm nổi một hệ thống đấu với Watson của IBM không?"*

Hai phần độc lập.

### Phần 1 — QA với Wikipedia (13 điểm)

Trả lời câu hỏi `SPOUSE-OF(x, y)` bằng relation extraction. Cho tên **vợ**,
tìm tên **chồng**. Trả lời theo format Jeopardy:

```
Who is Arnold Schwarzenegger?
```

Phải dùng **cả hai** phương pháp:

| `use_infobox` | Phương pháp | Ràng buộc |
|---|---|---|
| `True` | Infobox có cấu trúc | **chỉ** infobox, không đụng phần thân bài |
| `False` | Text pattern kiểu Hearst (1992) | **không được** chạm infobox |

> ⚠️ Đề cảnh báo: *"Dùng Infobox khi `use_infobox` bằng `False` có thể khiến
> điểm thấp hơn dự kiến, kể cả khi bạn test cục bộ thấy điểm tốt."*
> Tức là họ **có** kiểm tra.

Cấm dùng thông tin ngoài ở phần này (ví dụ seed set quan hệ).

### Phần 2 — QA với Google (11 điểm)

Trả lời *"Where is the location of X?"* với X là công trình/địa danh, bằng
cách trích câu trả lời từ **Google snippet đã gắn nhãn NER**.

Trả về `Location(city, country)` — `country` là **tên bang** nếu ở Mỹ.

Ở phần này đề **cho phép** dùng thông tin ngoài (gazetteer) thông qua
`process_queries()`.

## ⚠️ Thang điểm quyết định chiến lược

```
đúng      -> +1
sai       -> -1      ⬅ ĐOÁN SAI BỊ PHẠT
No Answer ->  0
```

| Hệ thống | Kết quả | Điểm |
|---|---|---|
| Trả lời 10 câu, 7 đúng 3 sai | recall cao | **+4** |
| Trả lời 5 câu, đúng cả 5 | precision cao | **+5** |

**Ưu tiên precision.** Khi không chắc, trả `No Answer`. Đây là bài duy nhất
trong khóa mà việc *im lặng* được thưởng — và đó chính là bài học về thiết
kế hệ thống QA thực tế.

## Chạy

```bash
make pa8
# hoặc
python3 evaluate.py              # cả 2 phần
python3 evaluate.py --part 1 -v  # chỉ Wikipedia, in từng đáp án
python3 evaluate.py --part 2 -v  # chỉ Google
python3 evaluate.py --errors     # ghi lỗi vào NOTES.md
pytest tests -q
```

## Chỗ cần sửa

| File | Hàm | Phần |
|---|---|---|
| `wiki.py` | `WikiQA.process_file()` | 1 |
| `googling.py` | `Googling.guess_location()` | 2 |

Đề bài: *"Đừng sửa các method có sẵn khác, kể cả `main()`, vì làm vậy có thể
phá script chấm điểm."* Bạn được viết bao nhiêu hàm phụ tùy thích, và ở Phần
2 được sửa thêm `process_queries()`.

## Pattern Hearst (1992)

Video `[4-3]/2`. Ý tưởng: một số cấu trúc bề mặt biểu đạt quan hệ khá tin cậy.

```
X is married to Y
X and his wife Y
X, who married Y
X married Y in <năm>
Y is the wife of X          ⬅ ĐẢO vai trò
X's wife Y
```

Ví dụ nguyên văn của đề:

```
Ingrid Selberg is married to playwright [[Mustapha Matura]].
```

Chú ý từ đệm **"playwright"** chen giữa `to` và tên chồng. Pattern của bạn
phải chịu được vài từ đệm như vậy.

## Bẫy: khớp tên lệch dạng

Đề nói: *"tên người vợ có thể xuất hiện trong `small-wiki.xml` ở dạng hơi
khác so với trong `wives.txt`, nên bạn cần nghĩ ra cách sáng tạo để liên kết
hai bên."*

| Dạng lệch | Ví dụ |
|---|---|
| HTML entity | `Bj&ouml;rk` ↔ `Bjork` |
| hậu tố ngoặc | `Anne Hathaway (wife of Shakespeare)` |
| tên đệm | `Maria Owings Shriver` ↔ `Maria Shriver` |
| link có pipe | `[[Michelle Obama\|Michelle Robinson]]` — lấy **vế trái** |

Công cụ bạn cần đã viết từ **Tuần 1**:

```python
from common.edit_distance import damerau_levenshtein
```

Cả khóa học khép vòng ở đây.

## Bẫy: trang của chính người vợ

`small-wiki.xml` có trang riêng cho *Maria Shriver*, với infobox trỏ ngược
về Schwarzenegger. Nếu bạn không loại trang của chính người vợ ra, bạn sẽ
trả lời *"Who is Maria Shriver?"* — và bị trừ 1 điểm. Đây là bẫy có thật
trong dữ liệu Wikipedia.

## Chiến lược Phần 2

1. Trích mọi `<LOCATION>` từ title và snippet của 10 kết quả.
2. **Đếm phiếu** — địa danh xuất hiện ở nhiều kết quả thì đáng tin hơn.
   Đây là nguyên lý **redundancy** trong QA (video `[8-2]/3`), cũng là một
   trụ cột của Watson.
3. Pattern `"X, Y"` rất mạnh: `Paris, France` / `Chicago, Illinois`.
4. Gazetteer `US_STATES` đã có sẵn trong `googling.py`.
5. **Đặt ngưỡng tin cậy** — ứng viên hàng đầu chỉ có 1 phiếu thì đừng đoán.

## Kiến thức liên quan

- Video: `[4-3]` Relation Extraction (4 bài), `[8-2]` Question Answering (5 bài)
- Slide: `Other/Slide/Week 4/[3]rel.pdf`, `Other/Slide/Week 8/[2]qa.pdf`
- Sách: J+M chương 23 (tr.778–787)
- Bài đọc: Ferrucci et al. 2010, *Building Watson* (`Other/Reading/Week 8/`)
