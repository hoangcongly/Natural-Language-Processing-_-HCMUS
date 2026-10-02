# PA8 Jeopardy — nhật ký

## Bảng điểm

| Phần | Cấu hình | Điểm | Tối đa |
|---|---|---|---|
| 1 | Infobox (`use_infobox=True`) | | 10 (đề: 18 trên tập thật) |
| 1 | Text patterns (`use_infobox=False`) | | 10 |
| 2 | Google snippets | | 20 |
| | **TỔNG** | | 40 |

Tham chiếu (cài nhanh): Infobox +6, Text +6, Google +20.

## ⚠️ Chiến lược: PRECISION > RECALL

```
đúng      -> +1
sai       -> -1      ⬅ đoán sai bị PHẠT
No Answer ->  0
```

| Hệ thống | Kết quả | Điểm |
|---|---|---|
| A: trả lời 10 câu, 7 đúng 3 sai | recall cao | **+4** |
| B: trả lời 5 câu, đúng cả 5 | precision cao | **+5** |

B thắng dù trả lời ít hơn một nửa. **Luôn đặt ngưỡng tin cậy.**

Ngưỡng bạn chọn:

- Phần 1:
- Phần 2:

## Phần 1 — danh mục pattern

### Infobox

| Dạng markup | Ví dụ | Đã xử lý |
|---|---|---|
| link đơn giản | `[[Maria Shriver]]` | ⬜ |
| link có pipe (lấy VẾ TRÁI) | `[[Michelle Obama\|Michelle Robinson]]` | ⬜ |
| `{{nowrap\|...}}` | `{{nowrap\|[[X]] (1986–present)}}` | ⬜ |
| `{{marriage\|X\|năm}}` | `{{marriage\|[[Rita Wilson]]\|1988}}` | ⬜ |
| hậu tố ngoặc | `[[Anne Hathaway (wife of...)\|Anne Hathaway]]` | ⬜ |
| HTML entity | `Bj&ouml;rk` ↔ `Bjork` | ⬜ |

### Text pattern (Hearst-style)

| Pattern | Ví dụ | Đã xử lý |
|---|---|---|
| `X is married to Y` | có từ đệm: `married to playwright Y` | ⬜ |
| `X and his wife Y` | | ⬜ |
| `X, who married Y` | | ⬜ |
| `X married Y in <năm>` | | ⬜ |
| `Y is the wife of X` | **đảo vai trò** | ⬜ |
| `X's wife Y` | | ⬜ |

## Bẫy đã biết

- [ ] **Loại trang của chính người vợ.** Trang "Maria Shriver" có infobox
      trỏ về Schwarzenegger. Không loại → bạn tự trả lời "Who is Maria Shriver?"
- [ ] Khớp tên lệch dạng → dùng `common.edit_distance.damerau_levenshtein`
- [ ] Không được chạm infobox khi `use_infobox=False` (đề có kiểm tra)

## Phần 2 — nhật ký

| Chiến lược | Điểm |
|---|---|
| lấy `<LOCATION>` đầu tiên | |
| + đếm phiếu trên 10 kết quả | |
| + pattern `"City, Country"` | |
| + gazetteer bang Mỹ | |
| + ngưỡng tin cậy (bỏ đoán khi phiếu thấp) | |

## Error analysis

<!-- evaluate.py --errors tự append -->

## Kết luận

-
