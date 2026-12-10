"""Central model registry and benchmark constants for OPRB evaluation."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Dict, List

OPRB_REPO_ID = "kpurkayastha/OPRB"
OPRB_CATEGORIES = ("text", "nontext")
EXPECTED_COUNTS = {"text": 6000, "nontext": 3000}

# Optical / physical grouping from the OPRB / DocRevive paper (Purkayastha et al., 2026)
OCCLUSION_GROUP_MAP: Dict[str, str] = {
    "Through_Stamp": "See-Through",
    "Through_Dust": "See-Through",
    "Black_Ink": "Dark Opaque",
    "Black_Scribble": "Dark Opaque",  # listed in the dataset card, absent from the test split
    "Sim": "Dark Opaque",  # "Synthetic Scribble" per the OPRB card: the test split's scribble type
    "White_Whitener": "Light Opaque",
    "White_Burnt": "Light Opaque",
}

# The test split only has 0.5 / 1.0 / 2.0 %; Sim and Through_Stamp file names carry no density
DENSITY_ORDER: List[str] = ["0p5pct", "1p0pct", "2p0pct", "3p0pct"]
NO_DENSITY_LABEL = "n/a"
DENSITY_LABEL_MAP: Dict[str, str] = {
    "0p5pct": "0.5%",
    "0.5pct": "0.5%",
    "1p0pct": "1.0%",
    "1.0pct": "1.0%",
    "1p5pct": "1.5%",
    "1.5pct": "1.5%",
    "2p0pct": "2.0%",
    "2.0pct": "2.0%",
    "3p0pct": "3.0%",
    "3.0pct": "3.0%",
}

# Fixed fair OCR prompt from the instructor reference notebook
INSTRUCTOR_OCR_PROMPT = (
    "Transcribe all text visible on this document page in natural reading order. "
    "Return only the transcription, without introductory text or explanations. "
    "Do not describe the page, and do not invent text that you cannot read."
)


@dataclass(frozen=True)
class ModelSpec:
    key: str
    display_name: str
    short_name: str
    family: str  # "OCR Model" | "Specialized OCR-VLM" | "General VLM"
    paradigm: str  # Fine-grained paradigm for tables/plots
    hf_or_pkg_id: str
    params_m: float  # Approximate total parameters in millions (for Pareto bubble plot)
    params_label: str
    default_precision: str
    default_max_tokens: int
    default_max_image_pixels: int
    default_prompt: str
    outputs_markup: bool
    runner_group: str  # Environment isolation group on molab

    def to_dict(self) -> dict:
        return asdict(self)


MODEL_REGISTRY: Dict[str, ModelSpec] = {
    "tesseract": ModelSpec(
        key="tesseract",
        display_name="Tesseract 5 (LSTM)",
        short_name="Tesseract-5",
        family="OCR Model",
        paradigm="Classical LSTM OCR",
        hf_or_pkg_id="tesseract-ocr-5 (eng)",
        # Debian tesseract-ocr-eng 1:4.1.0 ships tessdata_fast eng.traineddata (4,113,088 B):
        # integer LSTM [1,36,0,1 Ct3,3,16 Mp3,3 Lfys48 Lfx96 Lrx96 Lfx192 O1c111] ~0.39M weights.
        params_m=0.4,
        params_label="~0.4M (CPU)",
        default_precision="INT8 (CPU)",
        default_max_tokens=0,
        default_max_image_pixels=0,
        default_prompt="",
        outputs_markup=False,
        runner_group="tesseract",
    ),
    "ppocr_v5": ModelSpec(
        key="ppocr_v5",
        display_name="PaddleOCR (PP-OCRv6 medium)",
        short_name="PP-OCRv6",
        family="OCR Model",
        paradigm="2-Stage Modular OCR",
        # Key kept as "ppocr_v5" for result paths. paddleocr>=3.7 with lang="en" and no
        # ocr_version loads PP-OCRv6_medium_det (15.5M) + PP-OCRv6_medium_rec (19M); the full
        # run used paddleocr 3.8.0, so the evaluated model is PP-OCRv6 medium (34.5M params).
        hf_or_pkg_id="paddleocr==3.8.0 (PP-OCRv6_medium_det + PP-OCRv6_medium_rec)",
        params_m=34.5,
        params_label="34.5M",
        default_precision="FP32",
        default_max_tokens=0,
        default_max_image_pixels=0,
        default_prompt="",
        outputs_markup=False,
        runner_group="paddle",
    ),
    "surya": ModelSpec(
        key="surya",
        display_name="Surya OCR",
        short_name="Surya-OCR",
        family="OCR Model",
        paradigm="Transformer OCR + Layout",
        hf_or_pkg_id="surya-ocr==0.17.1",
        # surya 0.17.1 checkpoints: text_recognition/2025_09_23 (719.4M, BF16) +
        # text_detection/2025_05_07 (38.4M), counted from the safetensors headers.
        params_m=758.0,
        params_label="~760M",
        default_precision="BF16",
        default_max_tokens=0,
        default_max_image_pixels=0,
        default_prompt="",
        outputs_markup=False,
        runner_group="surya",
    ),
    "paddleocr_vl_1_6": ModelSpec(
        key="paddleocr_vl_1_6",
        display_name="PaddleOCR-VL-1.6 (0.9B)",
        short_name="PaddleOCR-VL-1.6",
        family="Specialized OCR-VLM",
        paradigm="Layout-First + Micro-VLM",
        hf_or_pkg_id="PaddlePaddle/PaddleOCR-VL-1.6",
        params_m=900.0,
        params_label="0.9B (+Layout)",
        default_precision="BF16",
        default_max_tokens=4096,
        default_max_image_pixels=1280 * 28 * 28,
        default_prompt="OCR:",
        outputs_markup=True,
        runner_group="paddle",
    ),
    "glm_ocr": ModelSpec(
        key="glm_ocr",
        display_name="GLM-OCR (0.9B)",
        short_name="GLM-OCR",
        family="Specialized OCR-VLM",
        paradigm="End-to-End / Layout Micro-VLM",
        hf_or_pkg_id="zai-org/GLM-OCR",
        params_m=900.0,
        params_label="0.9B",
        default_precision="BF16",
        default_max_tokens=4096,
        default_max_image_pixels=1540 * 1540,
        default_prompt="Text Recognition:",
        outputs_markup=True,
        runner_group="vllm",
    ),
    "deepseek_ocr_2": ModelSpec(
        key="deepseek_ocr_2",
        display_name="DeepSeek-OCR-2 (3B)",
        short_name="DeepSeek-OCR-2",
        family="Specialized OCR-VLM",
        paradigm="End-to-End Visual Causal Flow",
        hf_or_pkg_id="deepseek-ai/DeepSeek-OCR-2",
        params_m=3000.0,
        params_label="3.0B (MoE)",
        default_precision="BF16",
        default_max_tokens=4096,
        default_max_image_pixels=1540 * 1540,
        # Plain-text "Free OCR" mode: the grounding/markdown prompt emits <|det|>[[x1,y1,x2,y2]]
        # box tokens that inflate raw CER/WER against plain DocBank GT.
        default_prompt="<image>\nFree OCR.",
        outputs_markup=True,
        runner_group="vllm",
    ),
    "qwen2_5_vl_3b": ModelSpec(
        key="qwen2_5_vl_3b",
        display_name="Qwen2.5-VL-3B-Instruct",
        short_name="Qwen2.5-VL-3B",
        family="General VLM",
        paradigm="General Lightweight VLM (Ref.)",
        hf_or_pkg_id="Qwen/Qwen2.5-VL-3B-Instruct",
        params_m=3000.0,
        params_label="3.0B",
        default_precision="BF16",
        default_max_tokens=2048,
        default_max_image_pixels=1280 * 28 * 28,
        default_prompt=INSTRUCTOR_OCR_PROMPT,
        outputs_markup=False,
        runner_group="vllm",
    ),
    "qwen3_vl_4b": ModelSpec(
        key="qwen3_vl_4b",
        display_name="Qwen3-VL-4B-Instruct",
        short_name="Qwen3-VL-4B",
        family="General VLM",
        paradigm="General Lightweight VLM (Gen-3)",
        hf_or_pkg_id="Qwen/Qwen3-VL-4B-Instruct",
        params_m=4000.0,
        params_label="4.0B",
        default_precision="BF16",
        default_max_tokens=2048,
        default_max_image_pixels=1280 * 28 * 28,
        default_prompt=INSTRUCTOR_OCR_PROMPT,
        outputs_markup=False,
        runner_group="vllm",
    ),
}

MODEL_ORDER: List[str] = [
    "tesseract",
    "ppocr_v5",
    "surya",
    "paddleocr_vl_1_6",
    "glm_ocr",
    "deepseek_ocr_2",
    "qwen2_5_vl_3b",
    "qwen3_vl_4b",
]


def get_model_spec(model_key: str) -> ModelSpec:
    if model_key not in MODEL_REGISTRY:
        valid = ", ".join(MODEL_ORDER)
        raise KeyError(f"Unknown model key '{model_key}'. Valid keys: {valid}")
    return MODEL_REGISTRY[model_key]
