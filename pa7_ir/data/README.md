# Data cho PA7 — Information Retrieval

## Tình trạng

| Thư mục / file | Nội dung |
|---|---|
| `RiderHaggard/raw/` | 60 file `.txt` — **tổng hợp do tôi sinh ra** |
| `queries.txt` | 5 query dev — **nguyên văn từ đề bài** |
| `solutions.txt` | đáp án tham chiếu — sinh bằng `make_solutions.py` |

5 query trong `queries.txt` là bản gốc của đề:

```
separation of church and state
priestess ritual sacrifice
demon versus man
african marriage queen
zulu king
```

60 "truyện" tổng hợp được sinh theo 8 chủ đề (zulu, priestess, demon,
marriage, church, africa, quest, battle) với từ vựng phù hợp, để 5 query
trên thực sự phân biệt được document. Tên file lấy theo tác phẩm thật của
Haggard.

## Lấy văn bản thật — có script sẵn

Haggard mất năm 1925 nên toàn bộ tác phẩm đã thuộc **public domain**:

```bash
python3 fetch_gutenberg.py             # xem sẽ tải gì
python3 fetch_gutenberg.py --download  # tải thật (có rate limit, lịch sự)
python3 make_solutions.py              # sinh lại solutions.txt cho corpus mới
```

Script tự bóc header/footer giấy phép Gutenberg, chỉ giữ nội dung truyện.

> ⚠️ `fetch_gutenberg.py` **ghi đè** các file tổng hợp hiện có. Sao lưu
> trước nếu bạn muốn giữ lại.

Bạn cũng có thể tải tay từ `gutenberg.org` (tìm "Rider Haggard") và đặt
file `.txt` vào `RiderHaggard/raw/`.

## `solutions.txt` — về việc nó được dựng lại

Đề gốc phát kèm `solutions.txt`. File đó đã mất, nên `make_solutions.py`
dựng lại bằng một cài đặt tham chiếu.

Script đó cố tình viết theo cấu trúc **khác hẳn** `ir_system.py` — dùng
`Counter`, cấu trúc dữ liệu khác, tên biến khác — để bạn không copy-paste
được trực tiếp. Nó là công cụ tạo ground truth, không phải lời giải.

Định dạng:

```
Query: zulu king
Boolean: <tên các doc chứa TẤT CẢ từ>
TFIDF-probe-doc: <một doc để đối chiếu giá trị tf-idf>
  tfidf[zulu] = 1.234567
  tfidf[king] = 0.891234
Cosine:
  <tên doc>	<score>
  ...
```

Harness so khớp với dung sai `1e-4`.

## Tokenizer

`IRSystem.tokenize()` cố tình giữ đơn giản: hạ chữ thường, giữ `[a-z0-9]+`.
Đừng đổi nó — nếu đổi, kết quả của bạn sẽ không còn khớp `solutions.txt`.
