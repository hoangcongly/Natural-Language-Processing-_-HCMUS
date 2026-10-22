# PA3 Sentiment — nhật ký

## Baseline

| Cách làm | Accuracy |
|---|---|
| Luôn đoán "pos" | 0.500 |
| Naive Bayes + add-1 (mục tiêu) | ~0.81 |

## Thí nghiệm BẮT BUỘC của đề

| Cấu hình | Accuracy (10-fold CV) |
|---|---|
| Không lọc stop-word | |
| Có lọc stop-word | |
| **Δ** | |

**Câu hỏi đề bài yêu cầu trả lời:** *"Does this approach affect average
accuracy?"*

Trả lời của bạn (đừng chỉ ghi số — giải thích CƠ CHẾ):

>

Gợi ý hướng suy nghĩ: trong stop list có những từ nào mang tín hiệu cảm xúc?
`not`, `no`, `nor`, `but`, `very`... Chuyện gì xảy ra với review
*"not good at all"* khi bỏ `not`?

## Chẩn đoán theo con số

| Bạn thấy | Nguyên nhân thường gặp |
|---|---|
| ~0.50 | đoán bừa — quên `log P(c)`, hoặc luôn trả về một lớp |
| ~0.60–0.70 | sai mẫu số smoothing (dùng vocab riêng từng lớp thay vì toàn cục) |
| ~0.78 | thiếu smoothing, hoặc xử lý OOV sai |
| ~0.81 | ✅ đúng |
| >0.90 | **rò rỉ data** — bạn đang test trên document đã train |

## Nhật ký thí nghiệm

<!-- evaluate.py --errors tự append -->

## Error analysis

<!-- evaluate.py --errors tự append -->

Sau khi đọc 20 review bị phân loại sai, phân loại chúng:

- [ ] Review **hỗn hợp**: khen cốt truyện, chê diễn xuất → mâu thuẫn nội bộ
- [ ] **Phủ định**: "not good", "far from great" → unigram không bắt được
- [ ] **Mỉa mai / châm biếm**
- [ ] Review kể lại **nội dung phim** (phim buồn ≠ review tiêu cực)
- [ ] Khác

## Mở rộng đáng làm

- [ ] **Binarized NB** (mỗi từ đếm tối đa 1 lần / document) — thường +2%,
      Pang & Lee cũng báo cáo điều này
- [ ] Bigram feature
- [ ] Xử lý phủ định: gắn hậu tố `_NOT` cho mọi từ từ sau `not` đến dấu câu
      tiếp theo (kỹ thuật của Das & Chen, video [3-2] có nhắc)
- [ ] So sánh với `sklearn.naive_bayes.MultinomialNB` — **chỉ sau khi** đã
      tự cài xong

## Kết luận

-
