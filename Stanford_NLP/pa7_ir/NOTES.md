# PA7 IR — nhật ký

## Tiến độ 4 phần

- [ ] #1 `index()` + `get_posting()`
- [ ] #2 `boolean_retrieve()`
- [ ] #3 `compute_tfidf()` + `get_tfidf()`
- [ ] #4 `rank_retrieve()` — cosine

Đề bài khuyên làm đúng thứ tự này: *"chúng xây trên nhau, và càng về sau
càng phức tạp hơn một chút."*

## Jaccard vs Cosine — so sánh trực tiếp

```bash
python3 evaluate.py --jaccard "zulu king"
python3 evaluate.py "zulu king"
```

| Query | Top-3 Jaccard | Top-3 Cosine |
|---|---|---|
| `zulu king` | | |
| `priestess ritual sacrifice` | | |

**Nhận xét cần viết ra:** vì sao Jaccard kém? (video `[7-2]/2`)

- không tính **tần suất** — xuất hiện 1 lần hay 50 lần như nhau
- không tính **độ hiếm** — `the` và `zulu` quan trọng ngang nhau
- phạt document dài một cách thô bạo (mẫu số là hợp của hai tập)

## Chẩn đoán khi cosine sai

| Triệu chứng | Nguyên nhân |
|---|---|
| Thứ tự đúng, giá trị lệch có hệ thống | **nhân idf vào query** — đề CẤM |
| Giá trị lớn hơn 1 | quên chuẩn hoá theo `\|\|d\|\|` |
| `math.domain error` | `log10(0)` — chỉ tính khi `tf > 0` |
| Doc không chứa từ query vẫn có score | duyệt nhầm toàn bộ doc thay vì posting list |
| Chậm | duyệt 60 doc cho mỗi từ thay vì dùng posting list |

## Mở rộng đáng làm

- [ ] **Positional index** → hỗ trợ phrase query (`"zulu king"` liền nhau).
      Video `[7-1]/5`.
- [ ] Thử các sơ đồ trọng số SMART khác: `lnc.ltc`, `bnn.bnn`
- [ ] Đo trên tập query lớn hơn: MAP, precision@k (MR+S chương 8)
- [ ] Nén posting list (variable byte encoding)

## Kết luận

-
