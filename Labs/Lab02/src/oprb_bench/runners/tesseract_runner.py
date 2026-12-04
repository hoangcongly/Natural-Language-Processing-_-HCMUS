"""Model 1: Tesseract 5 (LSTM classical OCR baseline, supports CPU multiprocessing)."""

from __future__ import annotations

import os
import shutil
import subprocess
import time
from concurrent.futures import ProcessPoolExecutor
from typing import List, Optional, Sequence

from PIL import Image

from ..config import get_model_spec
from .base import BaseModelRunner, PredictionOutput


def _tesseract_worker(args: tuple) -> tuple:
    image_path, lang, oem, psm = args
    t0 = time.perf_counter()
    try:
        import pytesseract

        with Image.open(image_path) as im:
            rgb = im.convert("RGB")
            text = pytesseract.image_to_string(
                rgb, lang=lang, config=f"--oem {oem} --psm {psm}"
            ).strip()
        return text, time.perf_counter() - t0, None
    except ImportError:
        cmd = [
            "tesseract",
            image_path,
            "stdout",
            "-l",
            lang,
            "--oem",
            str(oem),
            "--psm",
            str(psm),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        elapsed = time.perf_counter() - t0
        if proc.returncode != 0:
            return "", elapsed, f"tesseract exited {proc.returncode}: {proc.stderr.strip()}"
        return proc.stdout.strip(), elapsed, None
    except Exception as exc:
        return "", time.perf_counter() - t0, repr(exc)


class TesseractRunner(BaseModelRunner):
    """Tesseract 5 OCR runner (CPU-only, multiprocess batched for full 9,000 images)."""

    def __init__(
        self,
        lang: str = "eng",
        oem: int = 1,
        psm: int = 3,
        num_workers: Optional[int] = None,
        **kwargs,
    ) -> None:
        super().__init__(spec=get_model_spec("tesseract"), backend="tesseract-cpu", **kwargs)
        self.lang = lang
        self.oem = oem
        self.psm = psm
        self.num_workers = num_workers or max(1, (os.cpu_count() or 4) - 1)
        self.tesseract_version = "unknown"

    def load(self) -> None:
        if shutil.which("tesseract") is None:
            raise RuntimeError(
                "Tesseract binary not found on PATH. Install with `apt-get install tesseract-ocr` "
                "(Linux/molab) or `brew install tesseract` (macOS)."
            )
        proc = subprocess.run(["tesseract", "--version"], capture_output=True, text=True)
        self.tesseract_version = (proc.stdout or proc.stderr).splitlines()[0].strip()
        print(f"[Tesseract] Loaded {self.tesseract_version} (workers={self.num_workers})")

    def predict_one(self, image_path: str) -> PredictionOutput:
        text, elapsed, err = _tesseract_worker((image_path, self.lang, self.oem, self.psm))
        if err is not None:
            raise RuntimeError(err)
        return PredictionOutput(text=text, latency_sec=elapsed)

    def predict_batch(self, image_paths: Sequence[str]) -> List[PredictionOutput]:
        if len(image_paths) <= 1 or self.num_workers <= 1:
            return [self.predict_one(p) for p in image_paths]
        tasks = [(p, self.lang, self.oem, self.psm) for p in image_paths]
        outputs: List[PredictionOutput] = []
        with ProcessPoolExecutor(max_workers=min(self.num_workers, len(tasks))) as pool:
            for text, elapsed, err in pool.map(_tesseract_worker, tasks):
                if err is not None:
                    raise RuntimeError(err)
                outputs.append(PredictionOutput(text=text, latency_sec=elapsed))
        return outputs

    def measure_peak_vram_gib(self):
        return None

    def vram_measurement_method(self) -> str:
        return "CPU-only (no GPU memory used)"

    def extra_config_metadata(self) -> dict:
        return {
            "tesseract_version": self.tesseract_version,
            "lang": self.lang,
            "oem": self.oem,
            "psm": self.psm,
            "num_workers": self.num_workers,
        }
