# Data cho PA3 — Sentiment

## Tình trạng

`imdb1/` hiện chứa **400 review tổng hợp do tôi sinh ra** (200 pos / 200 neg),
kèm `english.stop` rút gọn.

Data mẫu này được thiết kế có chủ đích: các từ cảm xúc xuất hiện ở **cả hai
lớp**, chỉ khác tần suất — giống dữ liệu thật. Một cài đặt Naive Bayes đúng
sẽ đạt **~0.80** trên nó, rất sát con số ~0.81 của data thật. Nghĩa là bạn
có thể phát triển và debug hoàn toàn trên data mẫu này.

> Tôi đã cố ý **không** làm data dễ. Bản đầu tiên cho 100% accuracy và như
> thế là vô dụng — bạn sẽ tưởng mình làm đúng trong khi thực ra bài toán
> quá dễ.

## Lấy data thật — bài này DỄ khôi phục nhất

`imdb1` chính là **polarity dataset v2.0** của Bo Pang & Lillian Lee
(Cornell), vẫn công khai:

```
https://www.cs.cornell.edu/people/pabo/movie-review-data/
file: review_polarity.tar.gz  (2000 review: 1000 pos + 1000 neg)
```

Giải nén rồi đặt vào:

```
data/imdb1/pos/cv000_29590.txt
data/imdb1/neg/cv000_29416.txt
...
```

Đây đúng là bộ dữ liệu trong bài báo Pang & Lee 2002 mà đề bài tham chiếu
(`Other/Reading/Week 3/Thumbs up...pdf`).

## Cách chia fold

Tiền tố `cvNNN` trong tên file chính là chỉ số cross-validation:
fold = `NNN % 10`. Đề bài nói *"data đã kèm sẵn cách chia cross-validation"*
— chính là quy ước này, mô tả trong `poldata.README.2.0`.

`cross_validation_splits()` đã cài đúng quy ước này. Nhờ vậy kết quả của bạn
so sánh được trực tiếp với con số trong bài báo gốc.

## `english.stop`

File hiện tại là danh sách rút gọn (~120 từ). Stop list gốc của đề bài dài
hơn. Bản nào cũng được — miễn là bạn dùng **cùng một** file cho cả hai lần
chạy khi so sánh có/không lọc.
