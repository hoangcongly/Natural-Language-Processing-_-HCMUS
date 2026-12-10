"""Measure page skew on a stratified sample of OPRB text pages and relate it to Plain F1.

Used for the skew numbers in report Sections 2 and 4.3 (600 pages, 100 per occlusion type).

Steps:
  1. python scripts/measure_skew.py --write-list sample.txt
     (sampled with random_state=1 from the PP-OCRv6 per-page results, text category)
  2. extract only those images from OPRB test/text/img.tar.gz, e.g.
     curl -sL https://huggingface.co/datasets/kpurkayastha/OPRB/resolve/main/test/text/img.tar.gz \
       | tar -xzf - -C IMG_DIR -T sample.txt
  3. python scripts/measure_skew.py --img-dir IMG_DIR

Skew is estimated with a projection profile: the page (half resolution) is rotated
from -8 to +8 degrees in 0.25 degree steps, and the angle that makes the row-ink
profile sharpest (largest variance of row-to-row differences) is kept.
"""

from __future__ import annotations

import argparse
import gzip
import json
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
MODELS = ["tesseract", "ppocr_v5", "surya", "paddleocr_vl_1_6", "glm_ocr",
          "deepseek_ocr_2", "qwen2_5_vl_3b", "qwen3_vl_4b"]
COLS = ["sample_id", "category", "occlusion_type", "model_key", "plain_token_f1"]


def load_results() -> pd.DataFrame:
    rows = []
    for m in MODELS:
        with gzip.open(RESULTS / m / "per_image_results.jsonl.gz", "rt", encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                rows.append({c: r.get(c) for c in COLS})
    df = pd.DataFrame(rows)
    df["plain_token_f1"] = pd.to_numeric(df["plain_token_f1"])
    return df


def sample_ids(df: pd.DataFrame, per_type: int = 100, seed: int = 1) -> list[str]:
    base = df[(df.model_key == "ppocr_v5") & (df.category == "text")]
    s = base.groupby("occlusion_type", group_keys=False).sample(per_type, random_state=seed)
    return list(s.sample_id)


def skew_deg(path: str) -> tuple[str, float]:
    im = Image.open(path).convert("L")
    im = im.resize((im.width // 2, im.height // 2))
    best_angle, best_score = 0.0, -1.0
    for a in np.arange(-8, 8.01, 0.25):
        r = np.asarray(im.rotate(a, resample=Image.BILINEAR, fillcolor=255), dtype=float)
        score = np.var(np.diff((r < 140).sum(1).astype(float)))
        if score > best_score:
            best_angle, best_score = float(a), score
    return os.path.basename(path)[:-4], abs(best_angle)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write-list", type=Path, help="write the sampled image file names and exit")
    ap.add_argument("--img-dir", type=Path, help="folder with the extracted sample images")
    ap.add_argument("--out", type=Path, default=RESULTS / "analysis" / "skew_sample.csv")
    args = ap.parse_args()

    df = load_results()
    ids = sample_ids(df)
    if args.write_list:
        args.write_list.write_text("\n".join(i + ".jpg" for i in ids) + "\n", encoding="utf-8")
        print(f"wrote {len(ids)} names to {args.write_list}")
        return
    if not args.img_dir:
        ap.error("--img-dir is required unless --write-list is given")

    files = [str(args.img_dir / (i + ".jpg")) for i in ids]
    missing = [f for f in files if not os.path.exists(f)]
    if missing:
        raise SystemExit(f"{len(missing)} sample images missing, e.g. {missing[0]}")
    with ProcessPoolExecutor() as ex:
        skew = pd.DataFrame(list(ex.map(skew_deg, files, chunksize=8)), columns=["sample_id", "skew_deg"])
    skew.to_csv(args.out, index=False)

    n = len(skew)
    print(f"pages: {n}; skew > 1.5 deg: {(skew.skew_deg > 1.5).mean():.1%}; > 3 deg: {(skew.skew_deg > 3).mean():.1%}")
    d = df[df.sample_id.isin(skew.sample_id)].merge(skew, on="sample_id")
    straight = d[d.skew_deg <= 1.5].groupby("model_key").plain_token_f1.mean()
    tilted = d[d.skew_deg > 3].groupby("model_key").plain_token_f1.mean()
    print("Plain F1 (skew > 3) - (skew <= 1.5):")
    print((tilted - straight).reindex(MODELS).round(3).to_string())
    t = d[d.model_key == "tesseract"].assign(tilted=lambda x: x.skew_deg > 3)
    print("Tesseract Plain F1 by type, skew <= 3 vs > 3:")
    print(t.pivot_table(index="occlusion_type", columns="tilted", values="plain_token_f1").round(3).to_string())


if __name__ == "__main__":
    main()
