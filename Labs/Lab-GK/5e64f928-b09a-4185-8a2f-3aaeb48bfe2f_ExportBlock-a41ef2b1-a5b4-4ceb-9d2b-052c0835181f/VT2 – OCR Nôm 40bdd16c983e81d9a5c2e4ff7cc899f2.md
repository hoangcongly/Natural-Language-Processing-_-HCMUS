# VT2 – OCR Nôm

<aside>
📌

**Việc của bạn:** đọc chữ Nôm: thử công cụ, tách cột, chạy PaddleOCR, viết client API. VT1 chạy API hàng loạt cho cả nhóm, bạn nhận JSON. Làm trọn Phần 1 Tập 1 (312 cặp).

</aside>

<aside>
🔐

VT1 gửi riêng tài khoản dùng chung của nhóm. Token chỉ nằm trên máy người đang chạy API (VT1, hoặc bạn khi chạy thay), để trong biến môi trường. Không dán vào Notion, repo, Zalo chung hay ChatGPT.

</aside>

## Task của tôi

| Mã | Thẻ task (bấm để mở hướng dẫn) | Hạn | Chờ | Ai đang chờ bạn |
| --- | --- | --- | --- | --- |
| 2.1 | [Thử OCR Nôm trên 30 trang mẫu](%C4%90%E1%BB%93%20%C3%A1n%20NLP%20gi%E1%BB%AFa%20k%E1%BB%B3%20%E2%80%93%20Lu%E1%BA%ADt%20chung%20c%E1%BB%A7a%20nh%C3%B3m/B%E1%BA%A3ng%20task/Th%E1%BB%AD%20OCR%20N%C3%B4m%20tr%C3%AAn%2030%20trang%20m%E1%BA%ABu%2040bdd16c983e81f8b84cc4b7a1fe5cd8.md) | 08/11 | 1.2 | VT1 (duyệt công cụ), VT2, VT3 |
| 2.2 | [Viết client Kim Hán Nôm có giới hạn lượt và lưu kết quả](%C4%90%E1%BB%93%20%C3%A1n%20NLP%20gi%E1%BB%AFa%20k%E1%BB%B3%20%E2%80%93%20Lu%E1%BA%ADt%20chung%20c%E1%BB%A7a%20nh%C3%B3m/B%E1%BA%A3ng%20task/Vi%E1%BA%BFt%20client%20Kim%20H%C3%A1n%20N%C3%B4m%20c%C3%B3%20gi%E1%BB%9Bi%20h%E1%BA%A1n%20l%C6%B0%E1%BB%A3t%20v%C3%A0%20l%C6%B0u%20k%E1%BA%BF%2040bdd16c983e81c1bdeaf4cea5592e08.md) | 05/11 | 1.1 | VT2 |
| 2.3 | [Tách cột Nôm và lọc khung chữ](%C4%90%E1%BB%93%20%C3%A1n%20NLP%20gi%E1%BB%AFa%20k%E1%BB%B3%20%E2%80%93%20Lu%E1%BA%ADt%20chung%20c%E1%BB%A7a%20nh%C3%B3m/B%E1%BA%A3ng%20task/T%C3%A1ch%20c%E1%BB%99t%20N%C3%B4m%20v%C3%A0%20l%E1%BB%8Dc%20khung%20ch%E1%BB%AF%2040bdd16c983e810786b0f8d82ca52d67.md) | 10/11 | 2.1 | VT1 |
| 2.4 | [Chạy PaddleOCR toàn bộ trang Nôm làm bản nền](%C4%90%E1%BB%93%20%C3%A1n%20NLP%20gi%E1%BB%AFa%20k%E1%BB%B3%20%E2%80%93%20Lu%E1%BA%ADt%20chung%20c%E1%BB%A7a%20nh%C3%B3m/B%E1%BA%A3ng%20task/Ch%E1%BA%A1y%20PaddleOCR%20to%C3%A0n%20b%E1%BB%99%20trang%20N%C3%B4m%20l%C3%A0m%20b%E1%BA%A3n%20n%E1%BB%81n%2040bdd16c983e81baa449e9fee7bc738d.md) | 12/11 | 1.4, 2.1 | VT1, VT2, VT3 |
| 2.7 | [Làm sạch và sửa tay Phần 1 Tập 1](%C4%90%E1%BB%93%20%C3%A1n%20NLP%20gi%E1%BB%AFa%20k%E1%BB%B3%20%E2%80%93%20Lu%E1%BA%ADt%20chung%20c%E1%BB%A7a%20nh%C3%B3m/B%E1%BA%A3ng%20task/L%C3%A0m%20s%E1%BA%A1ch%20v%C3%A0%20s%E1%BB%ADa%20tay%20Ph%E1%BA%A7n%201%20T%E1%BA%ADp%201%2040bdd16c983e8190a7e8f04332d56bc9.md) | 21/11 | 2.4, 3.3 | VT2 |
| 2.8 | [Đạt 95% cho Phần 1 Tập 1](%C4%90%E1%BB%93%20%C3%A1n%20NLP%20gi%E1%BB%AFa%20k%E1%BB%B3%20%E2%80%93%20Lu%E1%BA%ADt%20chung%20c%E1%BB%A7a%20nh%C3%B3m/B%E1%BA%A3ng%20task/%C4%90%E1%BA%A1t%2095%25%20cho%20Ph%E1%BA%A7n%201%20T%E1%BA%ADp%201%2040bdd16c983e81ed8e84dff3fcc5f668.md) | 23/11 | 2.7, 3.5 | VT1 |

2.5, 2.6 do VT1 chạy; bạn viết client 2.2 và nhận JSON.

Bảng dưới tự cập nhật tiến độ, chỉ hiện task chưa Xong. 🟢 là làm được ngay.

[Untitled](VT2%20%E2%80%93%20OCR%20N%C3%B4m/Untitled%2040cdd16c983e81fc978cf4c2db74c313.csv)

## Lấy ảnh sách (chạy 1 lần trên máy bạn)

Làm được sau khi VT1 báo `[XONG] 1.2`. Ảnh không có trên Git, mỗi người tự tạo trên máy mình. Cần 745 MB trống cho ảnh.

**Bước 1.** Lấy code và cài thư viện:

```bash
git clone https://github.com/tranlong-373/nlp-nom-quocngu.git
cd nlp-nom-quocngu
py -3.12 -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
```

**Bước 2.** Lấy 4 PDF sách từ file zip thầy gửi. Chép thẳng vào `work/pdf/` (tự tạo thư mục), không để trong thư mục con, không đổi tên file.

**Bước 3.** Chạy từ thư mục gốc repo:

```bash
.venv/Scripts/python.exe src/pages/extract.py
```

Màn hình in số ảnh từng sách, cuối cùng phải là `Tổng: 1916 ảnh`.

**Ảnh lưu ở:** `work/<tên sách>/pages/<tên sách>.<số trang PDF>.jpg`. Tool chỉ tách ảnh, chưa chia thư mục `ch`, `vi`: việc đó thuộc task 1.4. Không push ảnh hay PDF lên Git.

## Kế hoạch API theo ngày

Quota API dùng hoặc mất, nên chạy sớm bằng client tối giản, bản đầy đủ làm sau. Client do VT2 viết, VT1 chạy hàng loạt trên máy VT1, VT2 chạy thay khi VT1 vắng (chốt 03/11). Phép tính và thí nghiệm ở [Tra cứu kỹ thuật (khung chung)](https://app.notion.com/p/Tra-c-u-k-thu-t-khung-chung-40bdd16c983e81d9b70dd84c7bdb0b81?pvs=21), mục OCR Nôm và hạn mức API.

**Hàng đợi:** theo thứ tự cặp trang (Quốc ngữ tăng dần = Nôm giảm dần) để người làm sạch đọc liền mạch. Chia đều ba người, mỗi đợt khoảng 100 trang mỗi người. Hàng đợi sinh tự động từ `config/books.yaml` (qn, nom, blank), không gõ tay; client in tổng hàng đợi trước khi chạy, khác 895 thì dừng và báo VT1. Trang blank trong dải không gọi API: Thánh Giáo Nôm 375, 387, 447, 481; Phần 2 Tập 1 Nôm 363. Mỗi đợt ≤ 300 trang (600 lượt/7 ngày); 895 trang = 1.790 lượt. Giả định 2 lượt/trang, cửa sổ cuộn 7 ngày, bắt đầu 05/11 (sau smoke test, khớp hạn thẻ 2.2). Nếu smoke test xong 04/11 thì chạy ngay, lợi 1 ngày.

| Đợt API | VT2: Phần 1 Tập 1 | VT1: Thánh Giáo + 55 cặp Phần 2 Tập 2 | VT3: Phần 2 Tập 1 + 110 cặp Phần 2 Tập 2 | Cộng dồn |
| --- | --- | --- | --- | --- |
| 1 · 05–07/11 | 104 trang: Quốc ngữ 11–114 (Nôm 640→537) | 99 trang: Phần 2 Tập 2 Quốc ngữ 117–171 (Nôm 232→178, 55 cặp) + Thánh Giáo Quốc ngữ 9–53 (Nôm 494→450, trừ 481; 44 trang) | 97 trang: Phần 2 Tập 1 Quốc ngữ 7–30 (Nôm 374→351, trừ 363, có mục lục; 23 trang) + Phần 2 Tập 2 Quốc ngữ 7–80 (Nôm 342→269) | 300 |
| 2 · 12–14/11 | 105 trang: Quốc ngữ 115–219 (Nôm 536→432) | 95 trang: Thánh Giáo Quốc ngữ 54–151 (Nôm 449→352, trừ 447, 387, 375) | 99 trang: Phần 2 Tập 2 Quốc ngữ 81–116 (Nôm 268→233) + Phần 2 Tập 1 Quốc ngữ 31–93 (Nôm 350→288) | 599 |
| 3 · 19–21/11 | 103 trang: Quốc ngữ 220–322 (Nôm 431→329) | 98 trang: Thánh Giáo Quốc ngữ 152–249 (Nôm 351→254) | 95 trang: Phần 2 Tập 1 Quốc ngữ 94–188 (Nôm 287→193) | 895 |
- 55 cặp Phần 2 Tập 2 của VT1 nằm ở đợt 1 vì 3.7 của VT3 đang chờ phần này (thẻ 1.6). VT3 làm Phần 2 Tập 2 sớm (xong trong đợt 2) để cùng VT1 ghép đủ 165 cặp cho 3.7.
- Mỗi đợt chạy 3 ngày liền, mỗi ngày 100 trang (kịch bản mẫu; client chạy mọi ngày còn quota) (200 lượt), máy bật ít nhất 4 giờ vì giới hạn 50 lượt/giờ. Client tự chờ, chạy liên tục là được.
- Nếu tuần tính theo lịch Thứ Hai–Chủ Nhật thì đợt 2 và 3 về sớm hơn (09–11/11 và 16–18/11).
- Chỉ chạy từng trang, không ghép 2 trang một ảnh (Lead quyết 03/11). Nếu thầy xác nhận upload không tính lượt thì xong sớm hơn (khoảng 12/11), đây chỉ là kịch bản mở.
- 30 trang pilot và 5 trang chuẩn lấy từ đầu đợt 1 (đợt 1 có đầu cả 4 sách, kể cả mục lục Nôm của Phần 1 Tập 1, Phần 2 Tập 1, Thánh Giáo), nên 5 cặp chuẩn đủ 4 sách và không tốn lượt thừa.
- Đợt 3 về ngày 21/11, trùng hạn thẻ làm sạch: Lead chốt 03/11: lô đợt 3 (296 trang: Phần 1 Tập 1 Nôm 431→329, Thánh Giáo Nôm 351→254, Phần 2 Tập 1 Nôm 287→193) làm trên bản nền PaddleOCR trước, thay bằng JSON API (API về hết 21/11, thay 22/11). Quy tắc thay: 22/11 thay JSON API cho mọi trang đợt 3, rồi áp lại file vá (dòng vá không khớp cột vào hàng rà). Thay JSON API (22/11) và rà phần thay (23/11) thuộc thẻ 2.8; 2.7 xong trên bản nền + vá vào 21/11. Trang nào API chưa kịp thì giữ bản PaddleOCR và khai trong báo cáo (thẻ 2.6). Bắt đầu 04/11 thì đợt 3 về 20/11.

**Việc của VT2 theo ngày:**

| Ngày | Việc | Vào | Ra |
| --- | --- | --- | --- |
| 03–04/11 | Viết client tối giản (2.2 bản 1): hàng đợi, giới hạn lượt, lưu JSON từng trang, bỏ qua trang đã có, in header phản hồi. VT1 chạy smoke test 5 trang đầu hàng đợi (10 lượt) bằng client này tối 04/11 hoặc sáng 05/11, VT2 xem kết quả | 5 ảnh Nôm; token trong `KIMHANNOM_TOKEN` trên máy VT1 | JSON trong `work/<tên sách>/ocr_nom/kimhannom/`; dòng đầu `docs/api_usage.csv`; ghi chú bbox, thứ tự, header, upload có tính lượt không |
| 05/11 | VT1 bắt đầu đợt 1 (nếu smoke test xong 04/11 thì bắt đầu ngay 04/11), chạy từng trang. Mở PR 2.2 bản tối giản (hạn 05/11), kéo 2.2 sang Xong để 2.5 hiện 🟢 | Kết quả smoke test | PR 2.2 |
| 05–08/11 | 2.1: gõ chuẩn 5 trang, chạy PaddleOCR 30 trang trên máy cá nhân (tài liệu nội bộ, không đưa lên Kaggle hoặc Colab nếu chưa hỏi thầy), bảng so sánh lỗi ký tự (hạn 08/11) | JSON API 30 trang | `docs/pilot_nom.md`, `tests/data/gold_nom/` |
| 08–10/11 | 2.2 bản đầy đủ + test server giả (không muộn hơn 08/11). 2.3 tách cột (hạn 10/11) | 30 trang pilot, số cột đếm được | `src/nom/columns.py`, `tests/test_kimhannom.py` |
| 10–12/11 | Nhận JSON đợt 2 (VT1 chạy 12–14/11, thẻ 2.6). 2.4 PaddleOCR 895 trang (hạn 12/11) | 1.4 xong | JSON paddle (trang đợt 3 chạy trước) |
| 14/11 | Hạn thẻ 2.5 (VT1, đợt 1 chạy 05–07/11): VT2 hỗ trợ so sánh API với PaddleOCR trên 5 trang chuẩn sau 2.4 | Nhật ký lượt | Số cải thiện so với bản nền |
| 15/11 | Họp 30 phút sau 1.5, chốt công cụ và hàng đợi | Thẻ 1.5 | Quyết định |
| 13–21/11 | Nhận JSON đợt 3 (19–21/11, VT1 chạy). 2.7 làm sạch Phần 1 Tập 1 cuốn chiếu: đợt 1–2 từ JSON API, lô đợt 3 (Nôm 431→329) từ bản nền PaddleOCR; 2.7 xong lô đợt 3 trên bản nền + vá vào 21/11 (hạn 21/11); thay JSON API do thẻ 2.8 | 2.4, 3.3 (JSON của lô) | Label.txt qua validator |
| 22–23/11 | 2.8: thay lô đợt 3 bằng JSON API 22/11 và rà phần thay 23/11 (22/11 thay JSON API cho mọi trang đợt 3, áp lại file vá, PR sẵn để review; 23/11 rà hàng rà), rồi đạt 95% (hạn 23/11). VT1 đã chốt nhật ký lượt 21/11 (2.6), VT2 giúp liệt kê trang dùng PaddleOCR cho báo cáo. Viết nháp mục OCR Nôm vào Báo cáo VT2 (bản nháp đủ 23/11) | 2.7, 3.5 | csv, xlsx, báo cáo |
| 24/11 | Sáng: 1.9 rà chéo 20 trang mỗi tập Phần 2, sửa lỗi Phần 1 Tập 1. Chiều: đọc phần báo cáo của mình, giải nén zip, mở 1 trang PPOCRLabel, báo lỗi. 25–29/11 đệm, chỉ sửa khẩn | 1.9, 1.11 | 2.8 |

## Đọc trước (1 lần)

1. **Trang chủ:** mục Cách làm một task, Git, Review.
2. **Tra cứu kỹ thuật:** Bản đồ sách, OCR Nôm và hạn mức API, Định dạng dữ liệu chung.
3. Tài liệu `Hướng dẫn sử dụng API Kim Hán Nôm.pdf`.
- Cài thêm cho 2.1, 2.4 (chưa ghim): `pip install paddleocr paddlepaddle`, thử CPU trước với 30 trang, chỉ dùng GPU khi chạy 895 trang. Cần `numpy` cho tách cột (2.3). Cài xong và đo được thì báo VT1 ghim phiên bản. [chưa chắc] chưa thử trên Windows với Python 3.12.

## Làm với ai

**Bạn được review bởi:** VT1 · **Bạn review cho:** VT3 · **Báo cáo:** [Báo cáo VT2](VT2%20%E2%80%93%20OCR%20N%C3%B4m/B%C3%A1o%20c%C3%A1o%20VT2%2040bdd16c983e814fb6f9f70d7d1e5c52.md)

**Khi VT1 vắng:** bạn chạy API thay bằng client này và ghi tiếp vào `docs/api_usage.csv`.

### File bạn phụ trách

| File | Chứa gì |
| --- | --- |
| `src/nom/` | Client API, chạy OCR, tách cột, làm sạch Nôm |
| `tests/data/gold_nom/` | 5 trang Nôm gõ tay chuẩn |
| `docs/pilot_nom.md` | Kết quả thử. Nhật ký lượt gọi `docs/api_usage.csv` do VT1 ghi (VT2 ghi khi chạy thay) |
| `docs/patches/VT2_<tên sách>.csv` | File vá: mọi sửa tay (trang, cột, cũ, mới; cột page,col,op,old,new,note); danh sách trang đã sửa tay lấy từ đây |

### Câu hỏi vấn đáp nên chuẩn bị

- Vì sao API là bản đọc chính còn PaddleOCR chỉ tìm cột và dự phòng?
- Tỷ lệ lỗi ký tự tính thế nào? Kết quả trên 5 trang chuẩn là bao nhiêu?
- Chữ Nôm tự tạo khác chữ Hán thế nào, ảnh hưởng gì đến OCR?
- Thứ tự cột và thứ tự trang Nôm đọc ra sao?

[Báo cáo VT2](VT2%20%E2%80%93%20OCR%20N%C3%B4m/B%C3%A1o%20c%C3%A1o%20VT2%2040bdd16c983e814fb6f9f70d7d1e5c52.md)