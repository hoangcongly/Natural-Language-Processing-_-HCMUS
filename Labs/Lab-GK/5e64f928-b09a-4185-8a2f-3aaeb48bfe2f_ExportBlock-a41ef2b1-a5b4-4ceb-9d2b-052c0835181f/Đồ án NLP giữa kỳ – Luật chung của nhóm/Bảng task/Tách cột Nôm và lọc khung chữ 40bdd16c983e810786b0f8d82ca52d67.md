# Tách cột Nôm và lọc khung chữ

Báo lại: No
Còn chờ: 2.1 (VT2 OCR Nôm)
Giao cho: VT1
Hạn: November 10, 2026
Mã: 2.3
Phải chờ: Thử OCR Nôm trên 30 trang mẫu (https://app.notion.com/p/Th-OCR-N-m-tr-n-30-trang-m-u-40bdd16c983e81f8b84cc4b7a1fe5cd8?pvs=21)
Sách: Chung
Sẵn sàng?: ⏳ Đang chờ
Trạng thái: Chưa làm
Vai trò: VT2 OCR Nôm
Xong khi: split_columns(img_path) -> list[dict(col=1..n, points=[[x,y]]×4)] trong src/nom/http://columns.py, thứ tự phải sang trái, tọa độ theo ảnh gốc ở ch/. Lệnh python -m src.nom.columns "<sách>" ghi work/<sách>/columns/<ảnh>.json. pytest tests/test_http://columns.py qua. 30 trang pilot sai ≤2 cột/trang, phần sai ghi docs/columns_manual.csv. Hàm quy JSON Nôm (Kim Hán Nôm hoặc Paddle) về JSON trang: src/nom/to_http://page.py, lệnh python -m src.nom.to_page "<sách>" --src kimhannom|paddle ra work/<sách>/page_json/nom/<ảnh>.json theo định dạng JSON trang ở Tra cứu kỹ thuật; số box = số cột của 2.3; test tests/test_to_http://page.py chạy trên 30 trang pilot. Phía Quốc ngữ ra work/<sách>/page_json/qn/ (ghi ở 3.3).
Đang chặn: Chạy thông dây chuyền trên 5 cặp trang và nộp thử (https://app.notion.com/p/Ch-y-th-ng-d-y-chuy-n-tr-n-5-c-p-trang-v-n-p-th-40bdd16c983e8107830eeae2856396b4?pvs=21)
Đợt: Đ2 Dây chuyền 09-15/11

<aside>
🎯

**Mục tiêu:** có khung chữ theo cột đúng quy định, kể cả khi API không trả tọa độ.

</aside>

## ✅ Trước khi bắt đầu

- [ ]  Task **2.1** đã Xong.
- [ ]  Kéo thẻ sang **Đang làm**. Nhắn Zalo: `[BẮT ĐẦU] 2.3 Tách cột – nhánh feat/2.3-columns – dự kiến xong 10/11`

## 📁 File làm

`src/nom/columns.py`, `src/nom/to_page.py`, `tests/test_columns.py`, `tests/test_to_page.py`.

## 🛠️ Các bước

**Bước 1.** Tìm khung in, bỏ mọi thứ ngoài khung: tiêu đề bên `冊讖傳㛪`, số trang chữ Hán, `- 483 -`.

**Bước 2.** Tìm cột trong khung bằng hình chiếu mực dọc, kiểm tra với trang có cột ngắn và trang tiêu đề đoạn.

**Bước 3.** Hàng chữ có khoảng trắng trong cột thì tách box riêng. Chữ Nôm ghép từ hai ký tự nằm ngang đánh hai box riêng theo Quy định v1.1 trang 7.

**Bước 4.** Sắp thứ tự phải sang trái. Xuất đúng 4 điểm, tọa độ theo ảnh gốc.

**Bước 5.** Ghép chữ OCR vào cột. Không khớp thì ghi danh sách sửa tay. Đếm số cột mỗi trang trên 30 trang pilot để đối chiếu với số chuỗi API trả về (mục Ánh xạ ở Tra cứu kỹ thuật).

## 🔍 Kiểm tra trước khi mở PR

```bash
pytest tests/test_columns.py -q
```

Đã thử 30 trang. Mở 5 trang trong PPOCRLabel, khung ôm sát cột.

## 📤 Mở PR và bàn giao

PR `feat(nom): split columns and filter boxes (2.3)`. Reviewer: **VT1**. Merge xong: `[XONG] 2.3 – VT1 dùng được cho 1.5`.