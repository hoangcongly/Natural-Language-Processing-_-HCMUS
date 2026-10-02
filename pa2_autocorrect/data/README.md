# Data cho PA2 — Autocorrect

## Tình trạng

3 file trong thư mục này là **data mẫu do tôi tạo** (20 câu train, 10 câu
dev, 15 dòng edit count). Chúng đủ để pipeline chạy và test pass, nhưng
**quá nhỏ để đạt ngưỡng 0.11/0.13/0.18** của đề bài — với 20 câu thì bigram
add-one gần như vô dụng. Bạn cần data thật.

| File | Vai trò |
|---|---|
| `holbrook-tagged-train.dat` | corpus train language model (câu sạch) |
| `holbrook-tagged-dev.dat` | câu có lỗi chính tả, để đo accuracy |
| `count_1edit.txt` | bảng đếm phép sửa `x\|w` từ Wikipedia |

## Lấy data thật

**Corpus Holbrook.** Đây là tập lỗi chính tả của học sinh trung học do
David Holbrook thu thập, thường được phân phối như một phần của
*Birkbeck spelling error corpus* (Oxford Text Archive, công khai).

Tìm trên GitHub: `holbrook-tagged-train.dat`, `HolbrookCorpus`.

> ⚠️ Đề bài 2012 ghi: *"corpus này có trên mạng, đừng Google nó"* — vì hồi
> đó có test set ẩn cần bảo toàn. Giờ khóa học đã đóng, không còn test set
> ẩn nào để gian lận, nên việc tải corpus là hợp lệ. Chỉ cần **đừng tải bản
> đã sửa lỗi sẵn** — nó sẽ vô hiệu hoá bài tập.

**Bảng `count_1edit.txt`.** Lấy từ dữ liệu của Peter Norvig
(`norvig.com/ngrams/`, file `count_1edit.txt`) — đây chính là nguồn đề bài
dùng. Format: `<phép sửa>\t<số đếm>`, ví dụ `e|i\t917`.

## Format `.dat`

Mỗi dòng một câu. Lỗi chính tả được bọc trong thẻ:

```
I <ERR targ=have> hav </ERR> a cat .
```

`targ=` là dạng **đúng**, nội dung trong thẻ là dạng **sai**.
Câu không có thẻ `<ERR>` là câu sạch.

File **không** chứa `<s>` và `</s>` — `holbrook.py` tự thêm khi đọc.
