# PA5 PCFG — nhật ký

## Baseline

Grammar khởi tạo (S1 tối giản + S2 bigram):

```
PERPLEXITY : 47.17   (20 câu, 128 token)
```

## Nhật ký perplexity

Đo bằng `python3 pcfg_tool.py parse data/dev.sen *.gr`

| # | Thay đổi | Perplexity | Δ | Số câu rơi xuống S2 |
|---|---|---|---|---|
| 0 | grammar khởi tạo | 47.17 | — | ~11/20 |
| 1 | | | | |

> Cột cuối là cột quan trọng nhất trong giai đoạn đầu. Mục tiêu là kéo nó
> về 0 — mọi câu tiếng Anh hợp lệ đều nên được S1 parse.

## Hiện tượng ngữ pháp — checklist

| Hiện tượng | Câu ví dụ | Đã làm |
|---|---|---|
| Ngoại động từ + tân ngữ | `Arthur rides the horse .` | ✅ |
| Nội động từ (không tân ngữ) | `Arthur rides .` | ⬜ |
| Copula + NP | `Arthur is the king .` | ⬜ |
| Copula + Adj | `the king is weary .` | ⬜ |
| Liên từ nối NP | `Arthur and Guinevere ...` | ⬜ |
| Liên từ nối VP / S | | ⬜ |
| Câu hỏi yes/no | `does Arthur ride ?` | ⬜ |
| Câu hỏi wh- | `who rides the horse ?` | ⬜ |
| Phủ định | `Arthur does not ride .` | ⬜ |
| Mệnh đề quan hệ | `the knight that rides ...` | ⬜ |
| Bổ ngữ mệnh đề | `Arthur suggests that ...` | ⬜ |
| PP gắn vào NP | `the horse near the castle` | ✅ |
| PP gắn vào VP | `rides near the castle` | ⬜ |

## Dò trọng số START -> S1 / START -> S2

Đề bài nhấn mạnh: *"trọng số của START -> S1 và START -> S2 rất quan trọng
trong việc quyết định perplexity cuối cùng."*

| w(START→S1) | w(START→S2) | Perplexity |
|---|---|---|
| 1 | 1 | 47.17 |
| 5 | 1 | |
| 20 | 1 | |
| 100 | 1 | |

**Đây là một canh bạc**, đúng như tên mục "Placing your bets" trong đề:

- S1 quá nặng → câu nào S1 không parse được sẽ nhận xác suất cực thấp
- S2 quá nặng → mọi câu đều tầm thường, vì S2 rải xác suất quá mỏng

Chỉ tăng trọng số S1 **sau khi** S1 đã phủ được gần hết dev set.

## Kiểm tra bằng generate

```bash
python3 pcfg_tool.py generate -n 30 S1.gr S2.gr Vocab.gr
```

Câu vô nghĩa mà S1 sinh ra (ghi lại để sửa):

-

## Kết luận

-
