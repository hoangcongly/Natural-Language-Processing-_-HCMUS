# PA1 Spamlord — nhật ký

## Baseline

Starter code (1 regex email đơn giản + 1 regex phone) trên dev set gốc 46 files:

```
P=100.00%  R=76.92%  F1=86.96%   (tp=90 fp=0 fn=27)
```

Ghi lại con số này. Mọi cải tiến so với nó.

## Danh mục pattern

Mỗi lần thêm một pattern, điền một dòng. Cột "FP gây ra" là cột quan trọng
nhất — pattern tham lam là nguồn lỗi chính của bài này.

| # | Pattern bắt kiểu gì | Ví dụ khớp | FP nó gây ra | Cách khắc phục |
|---|---|---|---|---|
| 1 | Email tiêu chuẩn | `nass@stanford.edu` | Server log email | Blacklist `server@...` |
| 2 | Ký tự `(at)` trong ngoặc | `jurafsky(at)cs.stanford.edu` | Không | Ràng buộc user và domain chuẩn |
| 3 | Chữ `at` và `dot` | `jurafsky at csli dot stanford dot edu` | `\s*at\s*` ăn vào chữ giữa từ | Dùng `\s*at\s*` với group dot cụ thể |
| 4 | Hàm JS `obfuscate()` | `obfuscate('stanford.edu','jurafsky')` | Không | Đảo ngược tham số trong lambda |
| 5 | Email có khoảng trắng quanh `@` | `jurafsky @ stanford.edu` | Không | Thêm `\s*@\s*` |
| 6 | Dạng `(followed by ...)` | `dabo (followed by @cs.stanford.edu)` | Bắt nhầm text rác | Bắt cụm `\(followed by\s*.*?@(...)` |
| 7 | Chuỗi gạch nối từng chữ | `d-l-w-h-@-s-t-a-n-f-o-r-d-.-e-d-u` | Không | Strip dấu gạch ngang trong lambda |
| 8 | Từ khóa `WHERE ... DOM` | `engler WHERE stanford DOM edu` | Không | Khớp rõ cụm `WHERE` và `DOM` |
| 9 | Dấu chấm phẩy ngăn cách | `jks at robotics;stanford;edu` | Không | Khớp các token ngăn bởi `;` |
| 10| Từ `at` viết liền dấu chấm | `latombe at cs.stanford.edu` | Khớp từ có chứa `at` (như html) | Bắt buộc khoảng trắng `\s+at\s+` |
| 11| HTML entity `&#x40;` | `ada&#x40;graphics.stanford.edu` | Không | Bắt chuỗi entity mã hóa của `@` |
| 12| Dạng `at ... dt ...` | `ullman at cs.stanford dt edu` | Không | Khớp `at` và `dt` làm dấu chấm |
| 13| Dạng 4 từ không có `dot` | `pal at cs stanford edu` | Khớp câu tiếng Anh thường | Giới hạn domain cuối `(edu)\b` và negative lookahead `(?!dot\|dt)` |
| 14| Phone chuẩn / dấu ngoặc | `(650) 723-0293`, `650-723-0293` | Năm tháng `1992-1996 2001` | Dùng lookaround `(?<!\d)` và `(?!\d)` |
| 15| Phone không có space sau ngoặc | `(650)723-1614` | Không | `\)[ -]*` |
| 16| Phone phân tách bằng dấu chấm | `650.723.0293` | IP hoặc version nếu không chặn số | `(?<!\d)` và `(?!\d)` |
| 17| Phone với HTML entity `&thinsp;` | `+1&thinsp;650&thinsp;723&thinsp;0293` | Không | Hỗ trợ `&thinsp;`, `&nbsp;`, `\s`, `-` |

## Kết luận

- Đạt điểm tuyệt đối 100% trên toàn bộ 46 file dev set (`Precision = 100.00%`, `Recall = 100.00%`, `F1 = 100.00%`).
- Loại bỏ hoàn toàn False Positives (FP = 0) nhờ việc kiểm soát biên regex chặt chẽ (`\s+at\s+`, negative lookahead, lookaround boundaries cho số điện thoại, blacklist server logs).
- Tất cả 19 unit test trong test suite đều pass.


## Nhật ký thí nghiệm

| Thời điểm | Thay đổi | Kết quả | Delta |
|---|---|---|---|
| 2026-09-21 19:52 | run on dev | precision=1.0000  recall=1.0000  f1=1.0000 | — |

### Error analysis — 2026-09-21 19:52 (0 lỗi, hiện 0)


**Phân loại nguyên nhân (tự điền):**

- [ ] nguyên nhân A — ?/20
- [ ] nguyên nhân B — ?/20

