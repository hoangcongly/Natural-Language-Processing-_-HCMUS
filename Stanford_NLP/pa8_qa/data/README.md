# Data cho PA8 — Jeopardy

## Tình trạng

Toàn bộ 5 file là **data mẫu do tôi tạo**, mô phỏng đúng cấu trúc và quy mô
mà đề bài mô tả.

| File | Nội dung | Khớp đề bài ở chỗ |
|---|---|---|
| `small-wiki.xml` | 11 trang Wikipedia | 2 trang **không có Infobox** — đề nói điểm tối đa là 18 chứ không phải 20 "vì có hai bài không có Infobox" |
| `wives.txt` | 10 tên vợ | đề: "10 wives in the training set" |
| `gold.txt` | đáp án, phân tách bằng `\|` | đề: "một số người vợ có nhiều chồng, hoặc tên chồng xuất hiện ở nhiều dạng" |
| `landmarks.txt` | 10 địa danh + vị trí | định dạng `số\ttên\tcity/city2, country_or_state` |
| `googleResults_tagged.txt` | 10 truy vấn × 10 kết quả | **Saint Basil's Cathedral chỉ có 9** — đúng như đề ghi |

### Các bẫy có chủ đích trong `small-wiki.xml`

Mỗi trang được soạn để thử một khó khăn khác nhau:

| Trang | Thử điều gì |
|---|---|
| Arnold Schwarzenegger | `{{nowrap\|[[X]] (1986&ndash;present)}}` — markup lồng nhau |
| Barack Obama | `[[Michelle Obama\|Michelle Robinson]]` — link có pipe, phải lấy **vế trái** |
| Tom Hanks | `{{marriage\|[[X]]\|1988}}` — template khác |
| Abraham Lincoln | `[[Mary Todd Lincoln\|Mary Todd]]` — tên trong wives là vế phải |
| William Shakespeare | `[[Anne Hathaway (wife of Shakespeare)\|Anne Hathaway]]` — có hậu tố ngoặc |
| Matthew Barney | `Bj&ouml;rk` — HTML entity, wives.txt ghi "Bjork" |
| Mustapha Matura | **không có Infobox** — chỉ giải được bằng text pattern |
| Bill Clinton | **không có Infobox** — có cả `is married to` và `is the wife of` |

`Maria Shriver` cũng có trang riêng, với infobox trỏ ngược lại
Schwarzenegger. Nếu bạn không loại trang của chính người vợ, bạn sẽ tự trả
lời "Who is Maria Shriver?" — một bẫy có thật trong dữ liệu Wikipedia.

### Mức điểm tham chiếu

Một cài đặt tham chiếu nhanh (regex infobox + 5 pattern Hearst) đạt:

```
Phần 1 Infobox       : +6 / 10
Phần 1 Text patterns : +6 / 10
Phần 2 Google        : +20 / 20
```

Phần 1 cố tình **không dễ đạt trọn điểm** — đó là bản chất của relation
extraction. Phần 2 dễ hơn thực tế vì snippet tổng hợp sạch sẽ; snippet
Google thật lộn xộn hơn nhiều.

## Lấy data thật

**Phần 1 — Wikipedia.** Tải dump và lọc ra tập con:

```
https://dumps.wikimedia.org/enwiki/latest/
file: enwiki-latest-pages-articles.xml.bz2   (rất lớn — nên dùng bản simple wiki)
https://dumps.wikimedia.org/simplewiki/latest/
```

Hoặc dùng Wikipedia API lấy từng trang cụ thể. Giữ nguyên cấu trúc
`<page><title>...</title><text>...</text></page>`.

**Phần 2 — Google snippets.** Không thể thu thập tự động (vi phạm ToS của
Google). Ba lựa chọn hợp lệ:

1. Dùng **Google Custom Search JSON API** (có quota miễn phí)
2. Dùng **Bing Web Search API** hoặc **DuckDuckGo API**
3. Sao chép tay 10 kết quả cho mỗi truy vấn

Sau đó chạy qua **Stanford NER** để gắn nhãn `LOCATION` / `ORGANIZATION` /
`PERSON`, rồi lưu theo định dạng:

```
QUERY: <tên địa danh>
<tiêu đề>
<snippet có gắn nhãn NER>
<link>
                    <- dòng trống ngăn cách các kết quả
```

## Vòng khép kín với Tuần 1

Đề bài cảnh báo: *"tên người vợ có thể xuất hiện trong small-wiki.xml ở dạng
hơi khác so với trong wives.txt, nên bạn cần nghĩ ra cách sáng tạo để liên
kết hai bên."*

Công cụ cho việc đó chính là thứ bạn viết ở **Tuần 1**:

```python
from common.edit_distance import damerau_levenshtein
```

Cả khóa học khép vòng ở đây.
