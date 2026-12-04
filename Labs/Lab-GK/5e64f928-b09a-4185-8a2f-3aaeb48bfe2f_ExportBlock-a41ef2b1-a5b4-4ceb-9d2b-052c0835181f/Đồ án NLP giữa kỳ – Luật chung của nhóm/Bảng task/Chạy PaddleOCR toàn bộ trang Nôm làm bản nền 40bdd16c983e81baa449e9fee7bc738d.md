# Chạy PaddleOCR toàn bộ trang Nôm làm bản nền

Báo lại: No
Còn chờ: 2.1 (VT2 OCR Nôm)
Giao cho: VT1, VT2, VT3
Hạn: November 12, 2026
Mã: 2.4
Phải chờ: Phân loại trang và xử lý trang ngược đầu (https://app.notion.com/p/Ph-n-lo-i-trang-v-x-l-trang-ng-c-u-40bdd16c983e8111ac0fd50236e6cb74?pvs=21), Thử OCR Nôm trên 30 trang mẫu (https://app.notion.com/p/Th-OCR-N-m-tr-n-30-trang-m-u-40bdd16c983e81f8b84cc4b7a1fe5cd8?pvs=21)
Sách: Chung
Sẵn sàng?: ⏳ Đang chờ
Trạng thái: Chưa làm
Vai trò: VT2 OCR Nôm
Xong khi: Có JSON PaddleOCR cho 296 trang đợt 3 trước (Phần 1 Tập 1 Nôm 431→329, Thánh Giáo Nôm 351→254, Phần 2 Tập 1 Nôm 287→193), rồi đủ 895 trang Nôm, chạy lại được. Hàng đợi API theo thứ tự cặp trang theo 3 đợt (bảng ở trang VT2).
Đang chặn: Làm sạch và sửa tay Thánh Giáo Kinh Nguyện + 55 cặp Phần 2 Tập 2 (https://app.notion.com/p/L-m-s-ch-v-s-a-tay-Th-nh-Gi-o-Kinh-Nguy-n-55-c-p-Ph-n-2-T-p-2-40bdd16c983e81aa8f50e723b03f3d7d?pvs=21), Làm sạch và sửa tay Phần 1 Tập 1 (https://app.notion.com/p/L-m-s-ch-v-s-a-tay-Ph-n-1-T-p-1-40bdd16c983e8190a7e8f04332d56bc9?pvs=21), Làm sạch và sửa tay Phần 2 (trừ 55 cặp của VT1) (https://app.notion.com/p/L-m-s-ch-v-s-a-tay-Ph-n-2-tr-55-c-p-c-a-VT1-40bdd16c983e815695abe7fd972ca853?pvs=21)
Đợt: Đ2 Dây chuyền 09-15/11

<aside>
🎯

**Mục tiêu:** có khung cột và chữ dự phòng cho mọi trang mà không tốn lượt API. Kim Hán Nôm là bản đọc chính theo lời thầy.

</aside>

## ✅ Trước khi bắt đầu

- [ ]  Task **1.4, 2.1** đã Xong.
- [ ]  Kéo thẻ sang **Đang làm**. Nhắn Zalo: `[BẮT ĐẦU] 2.4 Bản nền Nôm – dự kiến xong 12/11`

## 📁 File làm

`src/nom/ocr_run.py`. Kết quả ở `work/<tên sách>/ocr_nom/paddle/`, không đưa lên Git.

## 🛠️ Các bước

**Bước 1.** Chạy PaddleOCR trên mọi trang `ch` trên máy cá nhân (tài liệu nội bộ, không đưa lên Kaggle hoặc Colab nếu chưa hỏi thầy). Tài liệu nội bộ (thầy 04/11): không đưa ảnh hay nội dung sách ra ngoài trường (Kaggle, Colab, Hugging Face công khai, AI công cộng); ngoại lệ Kim Hán Nôm do thầy cấp và repo riêng tư của nhóm. Chia lượt nhỏ theo giới hạn thời gian của nền tảng. Thứ tự (Lead chốt 03/11): chạy trước cho 296 trang đợt 3 vì API chỉ về ngày 21/11: Phần 1 Tập 1 Nôm 431→329 (103 trang), Thánh Giáo Nôm 351→254 (98 trang), Phần 2 Tập 1 Nôm 287→193 (95 trang). Sau đó tới phần còn lại (đợt 1–2, 600 trang). Nếu `result_bbox` rỗng hoặc GPU không kịp 895 trang trước 12/11 thì đảo lại: đợt 1–2 làm trước để có khung cột từ 13/11, đợt 3 xong trước 18/11.

**Bước 2.** Lưu JSON từng trang, chạy lại thì bỏ qua trang đã có.

**Bước 3.** Xếp trang theo độ khó: điểm tin cậy, số chữ, vết bẩn.

**Bước 4.** Đưa kết quả lên Drive hoặc Hugging Face riêng tư cho nhóm.

**Bước 5.** Vai trò của bản nền: thầy khuyên dùng Kim Hán Nôm cho toàn bộ trang, nên PaddleOCR dùng để tìm khung cột khi API không trả khung và làm dự phòng cho trang API chưa kịp. Trang nào dùng bản nền thì đánh dấu để thay khi API về và khai trong báo cáo.

**Chạy tiếp được:** lưu JSON ngay sau mỗi trang, ghi ra file tạm rồi đổi tên; có JSON thì bỏ qua; trang lỗi không tạo JSON để lần sau chạy lại; lỗi lặp 3 lần thì dừng. Tắt máy giữa chừng thì chạy lại đúng lệnh cũ. Mỗi công cụ một thư mục kết quả riêng.

Máy chạy: VT2 chạy trên máy VT2. Lead không chạy hộ. Chủ thẻ viết và chốt lệnh, kiểm kết quả, giữ code.

## 🔍 Kiểm tra

Trước hết đủ 103 + 98 + 95 file JSON của đợt 3, rồi đếm 312, 181, 165, 237 file JSON. Hết hạn mức GPU thì báo VT1 để chia lượt sang máy khác.

## 📤 Bàn giao

Nhắn `[XONG] 2.4 – bản nền Nôm tải ở liên kết, VT1, VT2 và VT3 làm sạch được lô nào đã có JSON, không chờ 1.5`.