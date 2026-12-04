# Thử OCR Nôm trên 30 trang mẫu

Báo lại: No
Giao cho: VT1 (duyệt công cụ), VT2, VT3
Hạn: November 8, 2026
Mã: 2.1
Phải chờ: Tách 4 PDF thành ảnh đúng hướng, giữ độ phân giải gốc (https://app.notion.com/p/T-ch-4-PDF-th-nh-nh-ng-h-ng-gi-ph-n-gi-i-g-c-40bdd16c983e819ba034e41daf7e5b0a?pvs=21)
Sách: Chung
Sẵn sàng?: 🔵 Đang làm
Trạng thái: Đang làm
Vai trò: VT2 OCR Nôm
Xong khi: Có 5 trang gõ tay chuẩn và bảng so sánh tỷ lệ lỗi ký tự, tốc độ của ít nhất PaddleOCR và Kim Hán Nôm. Nêu rõ API có trả tọa độ không. VT1 duyệt công cụ chọn.
Đang chặn: Tách cột Nôm và lọc khung chữ (https://app.notion.com/p/T-ch-c-t-N-m-v-l-c-khung-ch-40bdd16c983e810786b0f8d82ca52d67?pvs=21), Chạy PaddleOCR toàn bộ trang Nôm làm bản nền (https://app.notion.com/p/Ch-y-PaddleOCR-to-n-b-trang-N-m-l-m-b-n-n-n-40bdd16c983e81baa449e9fee7bc738d?pvs=21), Viết ghép đôi và tách câu, chạy trên 5 cặp trang (https://app.notion.com/p/Vi-t-gh-p-i-v-t-ch-c-u-ch-y-tr-n-5-c-p-trang-40bdd16c983e8130aa30db1504c878ec?pvs=21), Xây từ điển Nôm sang âm đọc và đo độ phủ (https://app.notion.com/p/X-y-t-i-n-N-m-sang-m-c-v-o-ph-40bdd16c983e811fbc98cf2892e0458a?pvs=21)
Đợt: Đ1 Chuẩn bị 02-09/11

<aside>
🎯

**Mục tiêu:** chọn công cụ đọc chữ Nôm dựa trên số đo trên chính sách của nhóm, không dựa trên cảm tính.

</aside>

## ✅ Trước khi bắt đầu

- [ ]  Task **1.2** đã Xong.
- [ ]  Đã có ảnh trên máy: làm theo mục Lấy ảnh sách ở [VT2 – OCR Nôm](../../VT2%20%E2%80%93%20OCR%20N%C3%B4m%2040bdd16c983e81d9a5c2e4ff7cc899f2.md).
- [ ]  Kéo thẻ sang **Đang làm**, điền **Người làm**. Nhắn Zalo: `[BẮT ĐẦU] 2.1 Thử OCR Nôm – nhánh feat/2.1-pilot-nom – dự kiến xong 08/11`

```bash
git switch main
git pull
git switch -c feat/2.1-pilot-nom
```

## 📁 File làm

| File | Viết gì |
| --- | --- |
| `docs/pilot_nom.md` | Kết quả và lệnh chạy lại |
| `tests/data/gold_nom/` | 5 trang gõ tay chuẩn, bộ dùng chung để đo sau này |

## 🛠️ Các bước

**Bước 1.** Chọn 30 trang: mỗi sách vài trang sạch, trang bẩn, trang có tiêu đề đoạn, trang mục lục. Lấy từ đầu hàng đợi API đợt 1 (xem trang VT2) để kết quả API dùng luôn, không tốn lượt thừa.

**Bước 2.** Gõ tay chuẩn 5 trang, nhờ VT1 soát.

**Bước 3.** Chạy PaddleOCR PP-OCRv5 trên máy cá nhân (tài liệu nội bộ, không đưa lên Kaggle hoặc Colab nếu chưa hỏi thầy). Tài liệu nội bộ (thầy 04/11): không đưa ảnh hay nội dung sách ra ngoài trường (Kaggle, Colab, Hugging Face công khai, AI công cộng); ngoại lệ Kim Hán Nôm do thầy cấp và repo riêng tư của nhóm. Chạy thêm Kim Hán Nôm (VT1 chạy lượt API trên máy VT1), chỉ gọi 30 trang và ghi từng lượt vào `docs/api_usage.csv`, vì cả nhóm dùng chung hạn mức.

**Bước 4.** Đo tỷ lệ lỗi ký tự trên 5 trang chuẩn, ghi riêng trang sạch và trang bẩn.

**Bước 5.** Kiểm tra `result_bbox` của API. Rỗng thì báo VT1 để đổi cách tìm cột. Kiểm thêm: `result_ocr_text` có một chuỗi mỗi cột không, thứ tự chuỗi là phải sang trái hay thứ tự mô hình, chuỗi có khoảng trắng đầu không (mục Ánh xạ ở Tra cứu kỹ thuật). In header phản hồi để tìm thông tin hạn mức.

**Bước 6.** So sánh PaddleOCR có và không có phóng to ảnh tạm.

## 🔍 Kiểm tra trước khi mở PR

1. Bảng trong `docs/pilot_nom.md` có tỷ lệ lỗi cho từng công cụ và loại trang.
2. Người khác chạy lại được bằng lệnh ghi trong file.
3. File ghi số chuỗi API trả về so với số cột đếm được, thứ tự chuỗi, bbox có hay rỗng, upload có tính lượt không (nếu biết).

## 📤 Mở PR và bàn giao

1. Push, mở PR `feat(nom): add ocr pilot results (2.1)`. Reviewer: **VT1**.
2. Kéo thẻ sang **Chờ review**, nhắn `[CHỜ REVIEW] 2.1 – link PR – nhờ VT1`.
3. Merge xong: `[XONG] 2.1 – VT2 làm được 2.3, 2.4 · VT3 có 5 trang Nôm chuẩn cho 3.2, 3.4`.