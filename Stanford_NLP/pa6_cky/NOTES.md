# PA6 CKY — nhật ký

## Mốc bắt buộc

- [ ] **miniTest khớp chính xác cây gold** ← làm xong cái này TRƯỚC
- [ ] MASC parse chạy được
- [ ] F1 ≥ 0.75 (data thật) / ≈ 0.89 (data mẫu trong repo)
- [ ] Câu 20 từ chạy trong thời gian hợp lý
- [ ] Cài vertical markovization bậc 2

## Baseline

`python3 evaluate.py --data masc --baseline`

| Parser | F1 | Ghi chú |
|---|---|---|
| BaselineParser | | unigram tagger + tra cứu thuộc lòng |
| CKY (markov=1) | | |
| CKY (markov=2) | | |

## Hiệu năng

| Thay đổi | ms/câu (20 từ) |
|---|---|
| bản cài đầu tiên | |
| duyệt theo luật thay vì theo cặp ký hiệu | |
| bỏ qua ô rỗng sớm | |

Đề bài: Java đạt ~5s cho câu 20 từ. Python sẽ chậm hơn — đó là điều đã lường
trước. Nhưng nếu bạn thấy >30s/câu thì có vấn đề thuật toán, không phải vấn
đề ngôn ngữ.

Tối ưu theo thứ tự hiệu quả:

1. **Duyệt theo LUẬT, không duyệt theo cặp ký hiệu.**
   Sai: `for b in states: for c in states: ...` → O(|states|²)
   Đúng: `for b in left_cell: for rule in grammar.get_binary_rules_by_left_child(b)`
2. Bỏ qua ngay nếu ô trái hoặc ô phải rỗng.
3. Dùng `dict` thưa cho mỗi ô, đừng dùng mảng đặc.
4. Chỉ thử luật mà `rule.right_child` thực sự có trong ô phải.

## Error analysis

<!-- evaluate.py --errors tự append -->

Phân loại lỗi parse:

- [ ] **PP-attachment** — PP gắn nhầm vào NP thay vì VP (hoặc ngược lại).
      Đây gần như chắc chắn là nhóm lớn nhất.
- [ ] Ranh giới coordination (`A and B` gắn sai tầng)
- [ ] Từ lạ bị gán sai POS tag
- [ ] Câu quá dài → cấu trúc sai từ tầng cao

## Ghi chú về vertical markovization

Đề hứa +2% F1. Trên data mẫu trong repo nó **không** cải thiện — vì treebank
tổng hợp được sinh ra từ chính một PCFG nên thoả mãn giả định độc lập một
cách hoàn hảo, không có gì để khai thác. Xem `data/README.md`.

Kết quả của bạn trên treebank THẬT:

| | F1 |
|---|---|
| markov=1 | |
| markov=2 | |
| Δ | |

## Kết luận

-
