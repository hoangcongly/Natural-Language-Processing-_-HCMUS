# Lab 02 — Evaluating Lightweight VLM and OCR Models on OPRB (9,000 Test Pages)

Bộ mã nguồn thực nghiệm, marimo notebooks cho **molab** (`molab.marimo.io`), pipeline phân tích tổng hợp và template báo cáo **LaTeX đúng 3 trang A4** (`< 4 pages`) đánh giá **8 mô hình nhẹ (≤ 4B, zero-shot)** trên toàn bộ tập test OPRB (6,000 `text` + 3,000 `nontext`).

## 1. Danh sách 8 mô hình đánh giá

| Key | Mô hình | Họ kiến trúc | Quy mô | Notebook molab |
|---|---|---|---|---|
| `tesseract` | Tesseract 5 (LSTM, eng tessdata_fast INT8) | OCR Model (Classical) | ~0.4M (CPU) | `01_run_tesseract.py` |
| `ppocr_v5` | PaddleOCR (PP-OCRv6 medium) | OCR Model (2-Stage) | 34.5M | `02_run_paddle_models.py` |
| `surya` | Surya OCR 0.17.1 | OCR Model (Transformer) | ~760M | `03_run_surya.py` |
| `paddleocr_vl_1_6` | PaddleOCR-VL-1.6 (`PP-DocLayoutV3` + VLM) | Specialized OCR-VLM | 0.9B | `02_run_paddle_models.py` |
| `glm_ocr` | GLM-OCR (`zai-org/GLM-OCR`) | Specialized OCR-VLM | 0.9B | `04_run_vllm_vlms.py` |
| `deepseek_ocr_2` | DeepSeek-OCR-2 (`deepseek-ai/DeepSeek-OCR-2`) | Specialized OCR-VLM | 3.0B (MoE) | `04_run_vllm_vlms.py` |
| `qwen2_5_vl_3b` | Qwen2.5-VL-3B-Instruct *(Baseline thầy)* | General VLM | 3.0B | `04_run_vllm_vlms.py` |
| `qwen3_vl_4b` | Qwen3-VL-4B-Instruct | General VLM | 4.0B | `04_run_vllm_vlms.py` |

> **Lưu ý về `ppocr_v5`:** khóa thư mục giữ tên cũ, nhưng mô hình đã chạy là **PP-OCRv6 medium** (`PP-OCRv6_medium_det` 15.5M + `PP-OCRv6_medium_rec` 19M). Từ `paddleocr` 3.7, `PaddleOCR(lang="en")` không truyền `ocr_version` sẽ tải PP-OCRv6; lần chạy đầy đủ dùng `paddleocr==3.8.0`. Runner giờ ghi rõ tên hai mô hình này để chạy lại cho cùng kết quả.
> Tham số Tesseract (~0.4M, INT8) đếm từ cấu hình mạng trong `eng.traineddata` của gói Debian `tesseract-ocr-eng 1:4.1.0` (bản tessdata_fast); Surya (~760M) đếm từ header safetensors của hai checkpoint `text_recognition/2025_09_23` và `text_detection/2025_05_07`.

## 2. Cấu trúc thư mục

- `src/oprb_bench/`:
  - `config.py`: bảng đăng ký 8 model, nhóm quang học (`See-Through`, `Dark Opaque`, `Light Opaque`), 4 mức mật độ.
  - `dataset.py`: tải **chỉ** `test/{text,nontext}/{img,gt}.tar.gz` vào `/tmp/oprb_test`, tạo tập con phân tầng 300 ảnh đo latency chuẩn (`latency_subset.json`), thống kê Dataset Statistics & vẽ hình mẫu 6 loại occlusion.
  - `metrics.py`: giữ nguyên 100% logic chấm điểm của notebook giảng viên (`Raw`) + track phụ `Plain-Text Normalized` (bóc Markdown/HTML công bằng cho mọi model).
  - `io_utils.py`: ghi checkpoint append-only `.jsonl` (`O(1)` thay vì ghi đè CSV `O(N^2)`), hỗ trợ resume & auto-backup lên Hugging Face Dataset repo riêng.
  - `runners/`: 8 runner chuyên biệt, hỗ trợ `vLLM` (BF16) + `Transformers` fallback + đo single-image latency (`batch=1`) & Peak VRAM.
  - `analysis.py`: tổng hợp cả 8 model → `results/analysis/master_*.csv`, `report_facts.md`, bảng LaTeX tiếng Việt (`report/generated/table_main.tex`, `table_dataset.tex`), hình chẩn đoán tiếng Anh (`results/analysis/figures/`) và lọc ví dụ định tính (`qualitative_candidates.json`).
  - `report_figures.py`: 3 hình tiếng Việt của báo cáo (`report/figures/fig_dataset_profile.pdf`, `fig_robustness_combined.pdf`, `fig_pareto.pdf`), vẽ chỉ từ các file trong `results/`.
- `scripts/`: các lệnh CLI (`prepare_dataset.py`, `run_model.py`, `analyze_results.py`, `build_qualitative.py`, `rescore_results.py`, `dataset_content_stats.py`, `make_report_figures.py`).
- `notebooks_molab/`: 5 notebook marimo độc lập theo từng nhóm thư viện (tránh xung đột pip trên `molab.marimo.io`).
- `report/`: mã nguồn LaTeX báo cáo 2 cột đúng 3 trang A4.

## 3. Chạy 1 lèo cả 8 mô hình trên `molab.marimo.io` (Khuyến nghị — 1 file, 1 nút bấm)

Bạn chỉ cần upload **duy nhất 1 file** `notebooks_molab/RUN_ALL_8_MODELS.py` lên `molab.marimo.io`:
1. Bật GPU **NVIDIA RTX Pro 6000 (96 GB VRAM)** trên header của molab.
2. *(Khuyến nghị chống mất dữ liệu nếu phiên 12h bị reset)*: Tạo 1 Hugging Face Dataset repo **private** (ví dụ `hoangcongly/oprb-lab02-backups`), dán `HF_TOKEN` vào mục **Secrets** trên molab, và nhập tên repo vào ô HF Backup trong notebook.
3. Chạy thử **Quick Smoke Test (5 pages/cat, ~10 phút + thời gian cài môi trường lần đầu)** trước để xác nhận các model chạy mượt (lưu riêng ở `lab02_outputs/smoke_test/`, không ảnh hưởng dữ liệu full). Ô **Git branch / tag** cho phép chạy thử code của một branch trước khi merge vào `main`.
   - Sau smoke test, mở `lab02_outputs/smoke_test/results/run_all_status.json`: mọi bước phải là `"ok"`. Model nào `"failed"` thì xem lý do trong `error` và trong `lab02_outputs/smoke_test/run_all.log`.
4. Đổi sang **Full Official Benchmark (ALL 9,000 pages, ~5–8 giờ)** và bấm **Start One-Shot Run**. Giữ tab trình duyệt mở; tiến trình hiển thị ngay trong notebook (thanh tiến độ tqdm được rút gọn còn 1 dòng/phút) và log đầy đủ nằm ở `lab02_outputs/full_9000/run_all.log`.
   - Script tự tạo 3 `uv` virtualenv tách biệt trong `/tmp/oprb_envs/` (không xung đột pip giữa `paddle`, `surya`, `vllm`), chạy mỗi model trong 1 subprocess giải phóng sạch VRAM, tự động resume từ `.jsonl`, và tự chạy `analyze_results.py` + `build_qualitative.py` cuối phiên.
   - Chịu lỗi: nếu cài `env_paddle` / `env_surya` thất bại hoặc không cài được `tesseract` (không có root/sudo), chỉ các model liên quan bị đánh dấu `failed`, các model còn lại vẫn chạy.
5. Khi xong, tải duy nhất file **`lab02_all_results.zip`** về giải nén vào `Labs/Lab02/` và biên dịch `cd report && make`. File `per_image_results.csv` không được đưa vào zip vì trùng nội dung với `per_image_results.jsonl`.
6. Mọi số trong `report/main.tex` lấy từ **`results/analysis/report_facts.md`** (bảng xếp hạng, text vs non-text, phạt markup, reading order, theo nhóm/loại/mật độ occlusion, Pareto) và các ví dụ định tính đã đối chiếu với `per_image_results.jsonl.gz`.

### Chấm lại offline (không cần GPU)
Mỗi `results/<model>/per_image_results.jsonl.gz` lưu sẵn đầu ra gốc của mô hình và GT, nên có thể chấm lại sau khi sửa độ đo:
```bash
python scripts/rescore_results.py          # tính lại plain_* (raw được kiểm lại trên 200 trang/model, không đổi)
python scripts/dataset_content_stats.py --gt-root /tmp/oprb_test   # thống kê nội dung trang cho Hình 1b-c
python scripts/analyze_results.py          # bảng, report_facts.md và 3 hình của báo cáo
cd report && make
```
*Ghi chú 12/2026:* bản đầu của `strip_markup` dùng regex `<[^>]+>`, xóa nhầm cả đoạn chữ nằm giữa dấu `<` và `>` (bất đẳng thức trong bài toán), làm sai Plain F1 trên 900–2,000 trang mỗi model. Regex giờ chỉ xóa thẻ HTML/MathML thật; toàn bộ kết quả đã được chấm lại bằng `rescore_results.py`. Sau đó `strip_markup` còn bỏ thêm ký hiệu giữ chỗ `##LTLine##`/`##LTFigure##` mà GT DocBank để lại cho nét kẻ và hình vẽ (45% token GT của `nontext`, 1.5% của `text`). Trang có GT rỗng sau khi bỏ ký hiệu (1 trang) không được tính trong Plain, nên Plain tính trên 8,999 trang.

### Ghi chú kỹ thuật (đã xác minh với PyPI / Hugging Face / mã nguồn vLLM, 12/2026)
- **Surya được ghim `surya-ocr==0.17.1` + `transformers<5`**: từ 0.20 trở đi Surya chuyển thành client cần Docker/Podman + NVIDIA Container Toolkit để tự dựng vLLM (molab không có) và trả về `.blocks` thay vì `.text_lines`.
- **DeepSeek-OCR-2 dùng prompt `Free OCR.`** (văn bản thuần). Prompt `<|grounding|>` sinh token tọa độ `<|det|>[[...]]` làm CER/WER raw bị phạt oan. `NGramPerReqLogitsProcessor` không còn trong vLLM hiện tại; trạng thái được ghi ở `run_config.json` → `ngram_repetition_guard`.
- **Peak VRAM** không được đo cho backend vLLM (vLLM cấp phát trước `gpu_memory_utilization` × VRAM cho KV-cache, nên mọi số đo đều ~80 GB và vô nghĩa). Phần Efficiency dùng số tham số và `weights_gib_est` (dung lượng trọng số ước tính).
- `env_vllm` / `env_surya` được cài bằng `uv pip install --torch-backend auto` (chọn bản PyTorch hợp driver GPU), tự lùi về cài thường nếu bản `uv` không hỗ trợ.

---

## 4. Quy trình chạy lẻ từng notebook trên `molab.marimo.io` (tùy chọn dự phòng)

### Bước 0 — Đóng gói code mang lên molab
Từ thư mục `Labs/Lab02/` trên máy Mac:
```bash
zip -r oprb_lab02_code.zip src scripts
```
*(Mỗi lần tạo 1 notebook trên molab, tải file `oprb_lab02_code.zip` vào file browser của notebook đó — notebook sẽ tự giải nén `src/` khi mở!)*

> **Mẹo cực quan trọng trên molab:**
> 1. Bật GPU **NVIDIA RTX Pro 6000 (96 GB VRAM)** ở nút Specs trên header của molab trước khi chạy notebooks `02`, `03`, `04`.
> 2. Tạo 1 **Hugging Face Dataset repo private** (ví dụ `username/oprb-lab02-backups`) và điền `HF_TOKEN` vào mục **Secrets** của molab + điền tên repo vào ô `hf_repo` trong notebook → cứ mỗi 500 ảnh sẽ tự đẩy `per_image_results.jsonl` lên HF, **không bao giờ lo molab reset sandbox mất dữ liệu!**
> 3. Dataset OPRB và HF model cache luôn nằm ở `/tmp` (scratch disk), chỉ có file `results/<model>/per_image_results.jsonl` (~30–50 MB) nằm trong workspace.

### Bước 1 — Chạy Dataset Statistics & tạo tập con Latency chuẩn
- Mở `notebooks_molab/00_dataset_stats.py` trên molab (CPU là đủ) → bấm **Download OPRB Test & Compute Stats**.
- Tải về máy `results/dataset_stats/` (gồm `dataset_stats.json`, `latency_subset.json`, các CSV) và `report/figures/fig_occlusion_grid.pdf`.

### Bước 2 — Smoke test (5 ảnh/category) rồi chạy Full 9,000 ảnh
1. **Model 1 (`tesseract`)**: mở `01_run_tesseract.py` trên molab hoặc chạy ngay local trên Mac M5:
   ```bash
   brew install tesseract
   python scripts/run_model.py --model tesseract --run-latency-bench
   ```
2. **Model 2 & 4 (`ppocr_v5`, `paddleocr_vl_1_6`)**: mở `02_run_paddle_models.py` (gắn RTX Pro 6000) → chạy `ppocr_v5` trước, rồi chọn `paddleocr_vl_1_6`. *(Nếu cần cài Paddle GPU đúng CUDA trên molab, chạy `!pip install paddlepaddle-gpu` trước khi bấm Run).*
3. **Model 3 (`surya`)**: mở `03_run_surya.py` (gắn RTX Pro 6000) → bấm Run.
4. **Model 5, 6, 7, 8 (`qwen2_5_vl_3b`, `qwen3_vl_4b`, `deepseek_ocr_2`, `glm_ocr`)**: mở `04_run_vllm_vlms.py` (gắn RTX Pro 6000):
   - Nên đặt `max_samples = 5` smoke-test 1 lượt cho mỗi model để xác nhận load chuẩn, sau đó xóa folder kết quả smoke-test và đặt `max_samples = 0` (**ALL 9,000 pages**) để chạy chính thức!
   - Tải về máy thư mục `results/<model_key>/` (hoặc tải từ HF backup repo) đặt vào `Labs/Lab02/results/<model_key>/`.

### Bước 3 — Tổng hợp 8 mô hình, vẽ biểu đồ & biên dịch PDF 3 trang
Sau khi gom đủ 8 thư mục kết quả về `Labs/Lab02/results/`:
```bash
python scripts/analyze_results.py
python scripts/build_qualitative.py
```
Kiểm tra:
- `results/analysis/master_overall.csv` (bảng tổng hợp 8 model)
- `results/analysis/qualitative_candidates.json` (chọn 3 ví dụ định tính sắc nét nhất điền vào mục 4.4)
- `report/generated/table_main.tex`, `report/generated/table_dataset.tex`
- `report/figures/fig_dataset_profile.pdf`, `report/figures/fig_robustness_combined.pdf`, `report/figures/fig_pareto.pdf`

Cập nhật nhận xét trong `report/main.tex` theo số liệu mới (nếu có) rồi biên dịch:
```bash
cd report && make
```
Kiểm tra số trang của `report/main.pdf` đảm bảo **đúng 3 trang A4** (`< 4 pages`).
