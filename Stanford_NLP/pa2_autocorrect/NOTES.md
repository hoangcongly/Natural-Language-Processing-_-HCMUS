# PA2 Autocorrect — nhật ký

## Ngưỡng của đề (dev set)

| Model | Ngưỡng | Đạt được | Ghi chú |
|---|---|---|---|
| Laplace Unigram | 0.11 | | |
| Laplace Bigram | 0.13 | | |
| Stupid Backoff | 0.18 | | |
| Custom | ≥ 0.18 | | model gì? |

## Checklist debug khi số quá thấp

- [ ] Đang dùng log space chưa? (`pytest tests -q` bắt được lỗi này)
- [ ] Bigram: mẫu số là `count(w_{i-1})`, KHÔNG phải tổng token?
- [ ] Đã thêm `<s>` / `</s>`? (`get_correct_sentence()` làm sẵn)
- [ ] OOV có xác suất > 0 chưa?
- [ ] Train trên câu ĐÚNG (`get_correct_sentence`), không phải câu lỗi?

## Nhật ký thí nghiệm

<!-- evaluate.py --errors tự append vào đây -->

## Error analysis

<!-- evaluate.py --errors tự append vào đây -->

Câu hỏi cần trả lời sau khi đọc 20 lỗi:

- Bao nhiêu lỗi là do **edit model** không sinh ra candidate đúng?
  (tức từ đúng cách từ sai hơn 1 phép edit → LM có tốt mấy cũng chịu)
- Bao nhiêu lỗi là do **language model** xếp sai thứ tự candidate?
- Chỉ nhóm thứ hai mới cải thiện được bằng công việc của bạn.

## Thí nghiệm bổ sung đáng làm

- [ ] Vẽ perplexity theo kích thước training set (dùng `common.metrics.perplexity`)
- [ ] So sánh discount d = 0.5 / 0.75 / 0.9 cho Kneser-Ney
- [ ] Thử trigram + interpolation, so với bigram KN

## Kết luận

-
