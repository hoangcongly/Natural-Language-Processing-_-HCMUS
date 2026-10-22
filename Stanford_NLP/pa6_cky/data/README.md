# Data cho PA6 — CKY

## `miniTest/` — LÀM CÁI NÀY TRƯỚC

3 câu train + 1 câu test, theo đúng tinh thần miniTest gốc: *"vừa đủ luật
trong tập train để câu test có một nhập nhằng do PP-attachment."*

```
train: the cat sat on the mat
       the dog saw the cat with a telescope      <- PP gắn vào VP
       a man ate the fish with a fork            <- PP gắn vào NP
test:  the cat saw the dog with a telescope
```

Câu test **phải khớp chính xác** cây gold. Đề bài nói rõ: đừng đụng vào MASC
trước khi miniTest chạy đúng.

Có luật unary, binary và ternary trong tập train — để bạn buộc phải xử lý
nhị phân hoá và unary closure.

## `masc/` — treebank thay thế

1200 cây train, 200 devtest, 200 test — **tổng hợp do tôi sinh ra**, thiết
kế để có nhập nhằng thật:

- PP gắn được vào **cả NP lẫn VP** → nhập nhằng PP-attachment thực sự
- NP chủ ngữ và NP tân ngữ có **phân phối khác nhau** (chủ ngữ hay là đại
  từ/danh từ riêng; tân ngữ dài hơn, hay có bổ ngữ)
- Từ vựng đủ lớn để test set có **từ lạ** (thử thách `Lexicon`)
- Có coordination (`and`) → thêm một nguồn nhập nhằng

Cài đúng cho **F1 ≈ 0.89** trên devtest.

### ⚠️ Một điểm thành thật về vertical markovization

Đề bài hứa parent annotation cho **+2% F1**. Trên treebank tổng hợp này,
nó **không** cho cải thiện — thậm chí giảm nhẹ (0.894 → 0.893).

**Đó không phải lỗi của bạn, và cũng không phải lỗi của đề.** Lý do sâu xa
rất đáng suy ngẫm:

> Parent annotation có tác dụng vì **ngôn ngữ thật KHÔNG thoả mãn giả định
> độc lập của PCFG**. Cây thật mang thông tin ngữ cảnh mà nhãn đơn không
> nắm bắt được.
>
> Nhưng treebank này được sinh ra **từ chính một PCFG**. Nó thoả mãn giả
> định độc lập một cách hoàn hảo, theo đúng định nghĩa. Không có sự phụ
> thuộc ngữ cảnh nào để khai thác, nên parent annotation chỉ làm grammar
> thưa hơn mà không thêm thông tin.

Đây chính là nội dung video `[6-2]/3 "PCFG Independence Assumptions"`, và
bạn đang nhìn thấy nó từ chiều ngược lại. Hãy **vẫn cài** `vertical_markovize`
(nó là TODO #3 và test kiểm tra nó), rồi chạy trên treebank thật để thấy
+2% như đề hứa.

## Lấy treebank thật

**MASC (Manually Annotated Sub-Corpus)** của American National Corpus — đúng
bộ mà đề bài dùng, và nó **công khai miễn phí**:

```
http://www.anc.org/data/masc/
```

Tải bản có annotation cú pháp (Penn Treebank format), rồi chuyển thành file
mỗi dòng một cây:

```
(ROOT (S (NP (DT The) (NN cat)) (VP (VBD sat))))
```

Đặt vào `data/masc/{train,devtest,test}.trees`.

Các lựa chọn khác: Penn Treebank sample có sẵn trong NLTK (`treebank`),
hoặc Universal Dependencies (cần chuyển từ dependency sang constituency).

## Định dạng

Mỗi dòng một cây, ngoặc đơn kiểu Penn Treebank. Nhãn gốc là `ROOT`.
Dòng trống bị bỏ qua.
