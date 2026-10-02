# PA4 NER — nhật ký

> Đây là bài **feature engineering**. Giá trị của nó nằm ở BẢNG DƯỚI ĐÂY,
> không phải ở con số F1 cuối cùng. Một bảng ablation đầy đủ chính là thứ
> phân biệt "làm xong bài" với "làm bài bản".

## Bảng ablation

Thêm **một nhóm mỗi lần**. Chạy `python3 evaluate.py --quiet`, điền một dòng.

| # | Nhóm feature | #feat/token | P | R | F1 | Δ F1 | Nhận xét |
|---|---|---|---|---|---|---|---|
| 0 | baseline (3 feature của đề) | 3 | 0.00 | 0.00 | 0.00 | — | học thuộc từ, không khái quát |
| 1 | + orthographic | | | | | | |
| 2 | + affix (prefix/suffix) | | | | | | |
| 3 | + ngữ cảnh (prev/next word) | | | | | | |
| 4 | + word shape | | | | | | |
| 5 | + gazetteer | | | | | | |
| 6 | + kết hợp prevLabel | | | | | | |

**Nếu một nhóm cho Δ ≤ 0: GIỮ LẠI DÒNG ĐÓ và ghi rõ.** Feature làm giảm
điểm là phát hiện có giá trị, không phải thất bại. Đừng lặng lẽ xoá nó.

## Viterbi vs Greedy

```bash
python3 evaluate.py --greedy
```

| Bộ feature | F1 Viterbi | F1 Greedy | Chênh |
|---|---|---|---|
| | | | |

Nếu chênh lệch ≈ 0, feature của bạn chưa thực sự khai thác `previousLabel`
— tức bạn đang dùng MEMM như một classifier độc lập từng token.

## Precision vs Recall

Theo dõi riêng hai chỉ số. Chúng kể hai câu chuyện khác nhau:

- **P cao, R thấp** → feature quá chặt, bỏ sót tên. Cần thêm feature khái quát.
- **P thấp, R cao** → bắt nhầm từ viết hoa không phải tên. Cần feature phân biệt.

## Error analysis

<!-- evaluate.py --errors tự append -->

Phân loại 20 lỗi:

- [ ] Từ **đầu câu** viết hoa nhưng không phải tên
- [ ] Địa danh / tổ chức bị nhận nhầm thành người (`Oakland`, `Google`)
- [ ] Tên lạ hoàn toàn, không có tín hiệu hình thái
- [ ] Ranh giới span sai (bắt được tên, trượt họ)
- [ ] Danh xưng bị gộp vào span (`Mr.` bị gán PERSON)

## Nhật ký thí nghiệm

<!-- evaluate.py --errors tự append -->

## Kết luận

-
