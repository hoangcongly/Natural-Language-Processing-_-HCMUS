"""Hậu kiểm, thống kê và sinh hình/bảng cho báo cáo Lab 01 (gán nhãn văn bia Hán Nôm).

Package này KHÔNG gán nhãn và KHÔNG sửa mã nguồn công cụ SinoNom-Annotation.
Nó chỉ đọc các file JSON đã xuất từ công cụ (Download All), gộp các phiên làm
việc, kiểm tra tính nhất quán và sinh hình minh hoạ / bảng LaTeX cho báo cáo.
"""

from .config import LabPaths
from .dataset import AnnotationDataset
from .pipeline import ReportPipeline

__all__ = ["LabPaths", "AnnotationDataset", "ReportPipeline"]
