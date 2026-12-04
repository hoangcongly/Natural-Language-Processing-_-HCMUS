#!/usr/bin/env python3
"""Render zoomed image panels for chosen qualitative examples for Page 3 of the report."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List

import matplotlib.pyplot as plt
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def render_qualitative_strip(
    candidates_path: Path,
    output_path: Path,
    buckets: List[str],
    crop_box: tuple | None = None,
) -> None:
    data = json.loads(candidates_path.read_text(encoding="utf-8"))
    chosen = []
    for b in buckets:
        items = data.get(b, [])
        if items:
            chosen.append((b, items[0]))
    if not chosen:
        raise RuntimeError(f"No qualitative candidates found for buckets={buckets}")

    fig, axes = plt.subplots(1, len(chosen), figsize=(3.2 * len(chosen), 3.6))
    if len(chosen) == 1:
        axes = [axes]

    for ax, (bucket, item) in zip(axes, chosen):
        img_path = Path(item["image_path"])
        if img_path.exists():
            with Image.open(img_path) as im:
                rgb = im.convert("RGB")
                if crop_box is not None:
                    w, h = rgb.size
                    rgb = rgb.crop(
                        (
                            int(w * crop_box[0]),
                            int(h * crop_box[1]),
                            int(w * crop_box[2]),
                            int(h * crop_box[3]),
                        )
                    )
                ax.imshow(rgb)
        else:
            ax.text(0.5, 0.5, "Image not found locally", ha="center", va="center")
        ax.axis("off")
        ax.set_title(
            f"{item['occlusion_type'].replace('_', ' ')} ({item['occlusion_density']})\n[{bucket.replace('_', ' ')}]",
            fontsize=8.0,
            fontweight="bold",
        )

    plt.tight_layout(pad=0.5)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=220, bbox_inches="tight")
    fig.savefig(output_path.with_suffix(".png"), dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(f"[SAVED] Qualitative strip -> {output_path}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--candidates",
        type=Path,
        default=ROOT / "results" / "analysis" / "qualitative_candidates.json",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "report" / "figures" / "fig_qualitative_strip.pdf",
    )
    parser.add_argument(
        "--buckets",
        nargs="+",
        default=[
            "see_through_vlm_win",
            "dark_opaque_precision_contrast",
            "light_opaque_hard_failure",
        ],
    )
    args = parser.parse_args()
    render_qualitative_strip(args.candidates, args.output, args.buckets)


if __name__ == "__main__":
    main()
