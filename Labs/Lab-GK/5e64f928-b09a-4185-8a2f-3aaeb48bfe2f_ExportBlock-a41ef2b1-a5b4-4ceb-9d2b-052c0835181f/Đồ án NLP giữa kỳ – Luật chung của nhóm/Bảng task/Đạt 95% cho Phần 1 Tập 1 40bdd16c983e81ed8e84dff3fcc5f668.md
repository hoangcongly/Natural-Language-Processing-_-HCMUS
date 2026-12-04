# Đạt 95% cho Phần 1 Tập 1

Báo lại: No
Chờ: JSON API đợt 3 về 21/11 (2.6). 2.6 trễ thì báo Lead, giữ bản nền và khai trong báo cáo.
Còn chờ: 2.7 (VT2 OCR Nôm), 3.5 (VT3 Quốc ngữ & dóng hàng), 2.6 (VT1 Trưởng nhóm)
Giao cho: VT1
Hạn: November 23, 2026
Mã: 2.8
Phải chờ: Làm sạch và sửa tay Phần 1 Tập 1 (https://app.notion.com/p/L-m-s-ch-v-s-a-tay-Ph-n-1-T-p-1-40bdd16c983e8190a7e8f04332d56bc9?pvs=21), Viết chấm điểm, xuất csv và xlsx tô màu (https://app.notion.com/p/Vi-t-ch-m-i-m-xu-t-csv-v-xlsx-t-m-u-40bdd16c983e812e8033d238db763a35?pvs=21), Chạy API Kim Hán Nôm đợt 2 và 3 theo hàng đợi (https://app.notion.com/p/Ch-y-API-Kim-H-n-N-m-t-2-v-3-theo-h-ng-i-40bdd16c983e8160b43be30ee6ffc370?pvs=21)
Sách: Phần 1 Tập 1
Sẵn sàng?: ⏳ Đang chờ
Trạng thái: Chưa làm
Vai trò: VT2 OCR Nôm
Xong khi: csv và xlsx đầy đủ. python -m src.package.run_book "Phần 1 Tập 1" in similarity ≥ 95,00 và spell_errors = 0. review_queue.csv không còn dòng có Kết luận trống. Có work/<sách>/out/<sách>.csv và .xlsx. Dán nguyên output lệnh (ngày, tử số, mẫu số) vào thẻ. Số chữ hai bên bằng nhau ở các cặp dịch âm. Cặp chưa bằng phải rà và xử lý, không mặc định được miễn.
Đang chặn: Rà chéo 20 trang ngẫu nhiên mỗi sách (https://app.notion.com/p/R-ch-o-20-trang-ng-u-nhi-n-m-i-s-ch-40bdd16c983e81a29414f8ed53be8e0b?pvs=21), Viết khung báo cáo, gom nháp và chụp phụ lục (https://app.notion.com/p/Vi-t-khung-b-o-c-o-gom-nh-p-v-ch-p-ph-l-c-40bdd16c983e81fc96d8d1e0b052427d?pvs=21)
Đợt: Đ3 Làm sạch 15-22/11

<aside>
🎯

**Mục tiêu:** có file dóng hàng cuối cùng cho sách, đạt chuẩn 95%.

</aside>

## ✅ Trước khi bắt đầu

- [ ]  Task **2.7, 3.5** đã Xong.
- [ ]  Kéo thẻ sang **Đang làm**.

## 🛠️ Các bước

**Bước 1.** 22/11 thay JSON API đợt 3 và áp lại vá. 23/11 rà hàng rà, PR sẵn. Sáng 24/11 làm 1.9. Chiều 24/11 làm 1.10, 1.11. Quy tắc thay (thẻ 1.3 Bước 6): 22/11 thay JSON API cho mọi trang đợt 3, kể cả trang đã vá khung, rồi áp lại file vá theo (trang, cột); dòng vá không khớp `old` vào hàng rà; trang API trả số chuỗi khác số cột vào danh sách sửa tay. Sửa chữ Nôm lô đợt 3 (đã hoãn) làm từ 22/11. Sau đó chạy ghép đôi và chấm. Xem danh sách câu nhiều chữ đỏ.

**Bước 2.** Phân biệt: lỗi OCR (sửa), ghép sai (sửa), đúng mà thiếu từ điển (ghi lại, không tự thêm).

**Bước 3.** Chạy lại đến khi đạt.

**Bước 4.** Nếu dưới 95% vì thiếu từ điển, tên riêng thì theo thầy 04/11 (chấp nhận, đếm riêng) ở trang Câu hỏi chờ thầy.

Chạy lại `run_book.py` sau khi thay JSON. Dừng rà khi đạt tầng C ở thẻ làm sạch.

## 🔍 Kiểm tra

Lệnh chấm in độ tương đồng. Mở xlsx và csv kiểm tra. Ghi lệnh và số liệu vào thẻ, kèm danh sách trang đợt 3 đã thay bằng JSON API và áp lại vá, dòng vá không khớp, trang số chuỗi khác số cột, và kết quả rà 23/11. PR sẵn.

- Công thức chốt 04/11 (thầy): mẫu số = số chữ Nôm; một cặp sai = 1 chữ đỏ; trần 5%.
- Cổng chính tả: số âm tiết Quốc ngữ không hợp lệ phải bằng 0; cặp đỏ mà cả hai bên là chữ hợp lệ (kiểu thánh/thang/tháng) vào hàng rà, người xem ảnh gốc quyết.

## 📤 Bàn giao

Nhắn `[CHỜ REVIEW] 2.8 – điểm X%, file ở liên kết – nhờ VT1`. Đạt thì sang **Xong**.