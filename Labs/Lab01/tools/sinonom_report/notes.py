"""Ghi chú ngắn của người gán nhãn cho từng mặt bia (dùng trong bản tóm tắt 1 trang).

Số liệu (ký tự, box, cờ trạng thái) luôn được tính từ JSON nộp bài; riêng phần
diễn giải là kết luận sau khi đối chiếu PDF ↔ ảnh bia, nên được khai báo ở đây
dưới dạng dữ liệu (chuỗi LaTeX) thay vì viết cứng trong file ``.tex``.
"""
from __future__ import annotations

IMAGE_NOTES: dict[str, str] = {
    "08456.jpg": r"PDF có 3 khuyên tròn 〇 (viết đài) bia không khắc và lặp 「約，約」 → loại 4 ký tự",
    "08457.jpg": r"PDF lặp 「阮文石」 → loại 3 ký tự; 7 box gộp cặp chữ nhỏ song song tách thành 14 box",
    "11508.jpg": r"Bia không có 子 trong 「壻子阮世家」, không khắc 〇×2 → loại 3; sửa lệch nhãn 219 box của bản nháp",
    "11509.jpg": r"時 có khắc (dị thể 旹, nhỏ) nên không thừa; thêm 2 box 一 (bản nháp lệch 86 box); trả lại 讃",
    "12231.jpg": r"Bia khắc 〇 sau 「本村」, PDF không ghi → MISS ở box \#142; 3 chữ mất □; 〔𥸷〕 Expert; trả lại 叶, 爱処, 是",
    "12867.jpg": r"PDF 「三等供田」, bia 「叄等田」 → loại 供; thêm box trán bia 延福禪寺, 下, 一; sửa 𫣞→儷 theo PDF",
    "12884.jpg": r"Trả lại 黎 (「黎朝龍德」); cột lớn nằm giữa các cột chữ nhỏ, thứ tự box theo trình tự đọc của PDF",
    "12885.jpg": r"Xoá 30 box trên chữ viết tay ở lề và vết bẩn",
    "12886.jpg": r"Trả lại 讃; trán bia đọc từ giữa ra, cột thần vị nằm giữa, thứ tự box đặt theo từng nhóm",
}
