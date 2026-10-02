# Data cho PA1 — Spamlord

## Tình trạng

Thư mục `dev/` hiện chứa **46 file gốc của Stanford**, cùng `devGOLD` (118 nhãn chuẩn)
được lấy từ gói bài tập chính thức `pa1-spamlord-v5`. Harness `evaluate.py` đã hoạt động
trực tiếp trên dữ liệu gốc này.

## Format

- `dev/<tên>` — file HTML thô, **không có đuôi mở rộng** (giống bản gốc).
- `devGOLD` — 3 cột phân cách bởi khoảng trắng: tên file, loại (`e`/`p`), giá trị.
- File bắt đầu bằng `.` (như `.DS_Store`) tự động bị bỏ qua.
