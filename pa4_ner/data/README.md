# Data cho PA4 — NER

## Tình trạng

`train.conll` (500 câu) và `test.conll` (150 câu) là **data tổng hợp do tôi
sinh ra**, thiết kế riêng cho mục đích dạy học:

**Kho tên trong train và test RỜI NHAU HOÀN TOÀN.** Mọi tên người trong
test set đều chưa từng xuất hiện khi train.

Vì sao làm vậy: baseline `word=X` sẽ đạt **F1 = 0%**. Không phải vì code
sai, mà vì học thuộc từng từ không khái quát hoá được sang từ mới. Đó chính
xác là bài học của PA4, và bạn thấy nó ngay lập tức thay vì đọc lý thuyết.

Data còn chứa **bẫy false positive** có chủ đích: những từ viết hoa nhưng
không phải tên người (`Oakland`, `Google`, `Congress`, `Washington`,
`Jackson`) — nên feature "viết hoa chữ đầu" một mình là chưa đủ.

### Đường cong tham chiếu trên data mẫu này

| Nhóm feature cộng dồn | F1 |
|---|---|
| baseline (3 feature của đề) | 0.00 |
| + orthographic (case, digit) | 0.00 |
| + affix (prefix/suffix 2-4) | 0.46 |
| + ngữ cảnh (prev/next word) | 0.74 |
| + word shape | **0.88** |
| + kết hợp prevLabel | 0.84 ⬅ **giảm** |

Hai điều đáng chú ý:

1. **Orthographic một mình không giúp gì** — vì `Oakland` và `Google` cũng
   viết hoa. Nó chỉ có giá trị khi kết hợp với feature khác.
2. **Nhóm cuối làm F1 GIẢM.** Thêm feature không phải lúc nào cũng tốt —
   nó có thể gây overfit. Đây là lý do đề bài buộc bạn làm ablation từng
   nhóm thay vì nhồi tất cả.

## Lấy data thật

| Lựa chọn | Ghi chú |
|---|---|
| **CoNLL-2003** | Chuẩn vàng cho NER tiếng Anh. Cần đăng ký (Reuters licence). |
| **CoNLL-2002** | Tiếng Tây Ban Nha / Hà Lan, tải tự do. |
| **WikiNER / WikiGold** | Tự do, sinh tự động từ Wikipedia. |
| **GMB (Groningen Meaning Bank)** | Tự do, có trên Kaggle. |

Chuyển về định dạng cột 2 trường rồi ánh xạ mọi nhãn không phải người về `O`:

```
Jenny	PERSON
lives	O
in	O
Oakland	O
.	O
            <- dòng trống = hết câu
```

## Gazetteer (cho nhóm feature 5)

Danh sách tên miễn phí:
- US Census: họ phổ biến nhất (`census.gov`, file `Names_2010Census.csv`)
- SSA: tên khai sinh theo năm (`ssa.gov/oact/babynames/`)

Đặt vào `data/first_names.txt` và `data/last_names.txt`, mỗi dòng một tên,
rồi nạp bằng `load_gazetteer()` trong `feature_factory.py`.
