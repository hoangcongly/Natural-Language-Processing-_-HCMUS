# Data cho PA5 — PCFG

| File | Vai trò |
|---|---|
| `dev.sen` | 20 câu phát triển, mỗi dòng một câu (token đã tách sẵn) |
| `allowed_words.txt` | danh sách từ được phép — **vocabulary đóng** |

## Về data mẫu

`dev.sen` và vocabulary là **do tôi soạn**, lấy cảm hứng từ grammar gốc của
Jason Eisner & Noah Smith mà đề bài tham chiếu (bối cảnh *Monty Python and
the Holy Grail*: Arthur, Guinevere, chalice, coconut, swallow...).

20 câu này được chọn có chủ đích để phủ các hiện tượng ngữ pháp khác nhau —
bạn sẽ thấy grammar khởi tạo parse được vài câu và trượt phần lớn:

| Câu | Hiện tượng cần thêm vào S1 |
|---|---|
| `Arthur rides the horse .` | ✅ grammar khởi tạo làm được |
| `Arthur is the king .` | copula (`is` không phải VerbT) |
| `the king is weary .` | bổ ngữ tính từ |
| `Arthur and Guinevere ride .` | liên từ + động từ nội động |
| `does Arthur ride the horse ?` | câu hỏi yes/no |
| `who rides the horse ?` | câu hỏi wh- |
| `Arthur does not ride the horse .` | phủ định |
| `the knight that rides the horse drinks .` | mệnh đề quan hệ |
| `Arthur suggests that Guinevere rides .` | bổ ngữ mệnh đề |
| `Uther Pendragon covers the land .` | terminal nhiều từ |

## Lấy data gốc

Đề bài ghi rõ nguồn: bài tập này phỏng theo homework của **Jason Eisner**
(Johns Hopkins) và **Noah Smith**, và *"chúng tôi tái sử dụng nguyên dạng
một số tài nguyên gốc của họ"*.

Tìm: `Jason Eisner grammar induction homework`, `S1.gr S2.gr Vocab.gr`,
trang JHU của Eisner (`cs.jhu.edu/~jason/465/`).

## Mở rộng vocabulary

Bạn **không được** thêm từ mới — đó là ràng buộc của đề. Nhưng nếu bạn tự
xây bài tập cho mình, chỉ cần thêm luật `Tag -> word` vào `Vocab.gr` rồi
chạy lại:

```bash
python3 pcfg_tool.py validate S1.gr S2.gr Vocab.gr
```

để cập nhật/kiểm tra `allowed_words.txt`.
