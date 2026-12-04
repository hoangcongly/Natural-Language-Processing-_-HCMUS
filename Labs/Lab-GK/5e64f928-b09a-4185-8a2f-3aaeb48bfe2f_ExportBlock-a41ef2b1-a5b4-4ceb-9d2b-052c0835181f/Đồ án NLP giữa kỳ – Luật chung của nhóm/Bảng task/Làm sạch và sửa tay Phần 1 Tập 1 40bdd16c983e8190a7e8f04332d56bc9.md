# Làm sạch và sửa tay Phần 1 Tập 1

Báo lại: No
Chờ: Làm sạch cuốn chiếu theo lô khi JSON Nôm của lô có; 1.5 chạy song song, lỗi quy trình sửa chung. 13/11: chỉ làm Tầng B thủ công theo file lệch của 3.4 Bước 6. Tầng A (run_http://book.py) chỉ dùng khi 3.5 và 1.5 đã merge. Trước đó không tự viết script ghép đôi riêng.
Còn chờ: 2.4 (VT2 OCR Nôm), 3.3 (VT3 Quốc ngữ & dóng hàng), 3.4 (VT3 Quốc ngữ & dóng hàng)
Giao cho: VT2
Hạn: November 21, 2026
Mã: 2.7
Phải chờ: Chạy PaddleOCR toàn bộ trang Nôm làm bản nền (https://app.notion.com/p/Ch-y-PaddleOCR-to-n-b-trang-N-m-l-m-b-n-n-n-40bdd16c983e81baa449e9fee7bc738d?pvs=21), Chạy OCR Quốc ngữ cả 4 sách và đối chiếu số trang (https://app.notion.com/p/Ch-y-OCR-Qu-c-ng-c-4-s-ch-v-i-chi-u-s-trang-40bdd16c983e81428a7cc3da44b8ffcb?pvs=21), Viết ghép đôi và tách câu, chạy trên 5 cặp trang (https://app.notion.com/p/Vi-t-gh-p-i-v-t-ch-c-u-ch-y-tr-n-5-c-p-trang-40bdd16c983e8130aa30db1504c878ec?pvs=21)
Sách: Phần 1 Tập 1
Sẵn sàng?: ⏳ Đang chờ
Trạng thái: Chưa làm
Vai trò: VT2 OCR Nôm
Xong khi: 312 cặp trang có Label.txt qua validator, khung đúng thứ tự. Mọi trang đặc biệt ở mục Bản đồ sách đã xử lý. Có danh sách trang đã sửa tay.
Đang chặn: Đạt 95% cho Phần 1 Tập 1 (https://app.notion.com/p/t-95-cho-Ph-n-1-T-p-1-40bdd16c983e81ed8e84dff3fcc5f668?pvs=21)
Đợt: Đ3 Làm sạch 15-22/11

<aside>
🎯

**Mục tiêu:** có chữ và khung sạch cho sách dài nhất, chủ yếu sửa chỗ máy báo lệch.

</aside>

## ✅ Trước khi bắt đầu

- [ ]  Task **2.4, 3.3** có JSON cho lô cần làm (làm theo lô). 1.5 chạy song song, lỗi quy trình sửa chung.
- [ ]  Dữ liệu API đợt 1 có từ 07/11, đợt 2 từ 14/11, đợt 3 từ 21/11 (bảng ở trang VT2). Làm sạch cuốn chiếu bắt đầu từ 13/11 khi JSON của lô có, không chờ 1.5 và không cần chờ đủ 312 trang. Trang đợt 3 xong trên bản nền cộng vá vào 21/11; thay JSON API và rà do thẻ 2.8.
- [ ]  Kéo thẻ sang **Đang làm**. Nhắn Zalo: `[BẮT ĐẦU] 2.7 Làm sạch Phần 1 Tập 1 – dự kiến xong 21/11`

## 🛠️ Các bước

**Làm theo 3 tầng (thầy: ưu tiên tự động hóa, chỉ sửa tay lỗi nặng).** Tầng A, máy: chạy `src/package/run_book.py` để ghép đôi, chấm điểm và tự chọn chữ có bằng chứng. Tầng B, người: chỉ xử lý hàng rà: trang lệch nhiều, sai số cột, âm tiết không hợp lệ, cặp hợp lệ nhưng khác nghĩa. Tầng C, máy kiểm: dừng rà khi sách đạt ít nhất 95%, `spell_errors = 0` và hàng rà đã có người quyết.

**Bước 1.** Chạy làm sạch tự động trên bản Nôm tốt nhất hiện có và bản Quốc ngữ. Đợt 1–2: API về trước khi làm sạch nên làm sạch thẳng trên JSON API, không phải thay. Lô đợt 3 (Quốc ngữ 220–322, Nôm 431→329) làm từ bản nền PaddleOCR và xong trên bản nền + vá vào 21/11, không lùi hạn (Lead chốt 03/11). Trước 21/11 lô này chỉ vá khung, xóa box, sửa Quốc ngữ; hoãn sửa chữ Nôm tới 22/11 (quy tắc ở thẻ 1.3 Bước 6). Việc thay bằng JSON API (22/11) và rà phần thay (23–24/11) làm ở thẻ 2.8. Nếu JSON API của lô chưa về lúc bắt đầu làm sạch: dùng bản PaddleOCR (2.4) như đợt 3, khai trang nào dùng bản nền trong báo cáo, thay bằng JSON API khi về theo quy tắc ở thẻ 1.3 Bước 6. Bản dịch gốc chưa hiệu đính, có thể sai: sửa lỗi của bản dịch ghi note "bản dịch gốc" trong file vá để báo cáo thống kê riêng.

**Bước 2.** Chạy ghép đôi, lấy danh sách đoạn lệch.

**Bước 3.** Sửa tay theo thứ tự nhiều lỗi nhất, nhìn ảnh gốc, không đoán chữ. Dùng âm tiết Quốc ngữ đứng cùng vị trí làm gợi ý cho chữ Nôm sai, rồi quyết định bằng ảnh gốc. Ghi mỗi lần sửa (`page,col,op,old,new,note`) vào file vá `docs/patches/VT2_<tên sách>.csv` (như 1.3, 1.6, 3.6) để chạy lại không mất công; danh sách trang đã sửa tay lấy từ file này:

- Loại dòng OCR lặp, rác, khoảng trắng bất thường.
- Chuẩn hóa dấu câu nhưng không đổi nghĩa.
- Giữ tên riêng, niên hiệu, số, đơn vị theo nguồn.
- Nôm viết liền, kiểm font. Quốc ngữ sửa chính tả.
- Tên riêng: thầy chấp nhận sai sót; xử lý riêng hoặc thủ công dựa bản dịch, báo riêng số đỏ do tên riêng.

**Bước 4.** Trang bẩn, nhất là mục lục Nôm khoảng trang 632–638 và các trang 459, 524: soát riêng.

**Bước 5.** Viết nháp mục OCR Nôm vào trang Báo cáo VT2.

## 🔍 Kiểm tra

- [ ]  Validator không báo lỗi.
- [ ]  Cổng chính tả: số âm tiết Quốc ngữ không hợp lệ phải bằng 0; cặp đỏ mà cả hai bên là chữ hợp lệ (kiểu thánh/thang/tháng) vào hàng rà, người xem ảnh gốc quyết.
- [ ]  Mở ngẫu nhiên 10 trang trong PPOCRLabel.
- [ ]  Lô đợt 3 (Nôm 431→329) xong trên bản nền + vá, file vá ghi đủ mọi sửa tay, chưa sửa chữ Nôm (hoãn tới 22/11).

## 📤 Bàn giao

Kéo thẻ sang **Chờ review**, nhắn `[CHỜ REVIEW] 2.7 – danh sách trang đã sửa ở liên kết – nhờ VT1`. Đạt thì sang **Xong**, VT2 làm tiếp 2.8.