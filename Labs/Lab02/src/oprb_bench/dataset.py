"""OPRB test-set downloader, manifest builder, stratified latency subset, and Dataset Statistics."""

from __future__ import annotations

import json
import random
import re
import shutil
import tarfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Sequence

import numpy as np
import pandas as pd
from PIL import Image
from tqdm.auto import tqdm

from .config import (
    DENSITY_LABEL_MAP,
    EXPECTED_COUNTS,
    NO_DENSITY_LABEL,
    OCCLUSION_GROUP_MAP,
    OPRB_CATEGORIES,
    OPRB_REPO_ID,
)
from .metrics import read_gt_records


def extract_flat(archive_path: str, destination: Path, allowed_suffix: str) -> int:
    """Safely extract only files matching allowed_suffix without directory traversal."""
    destination.mkdir(parents=True, exist_ok=True)
    count = 0
    with tarfile.open(archive_path, mode="r:gz") as archive:
        for member in tqdm(
            archive,
            desc=f"Extract {destination.parent.name}/{destination.name}",
            leave=False,
        ):
            if not member.isfile() or not member.name.lower().endswith(allowed_suffix):
                continue
            filename = Path(member.name).name
            target = destination / filename
            if not target.exists():
                stream = archive.extractfile(member)
                if stream is None:
                    continue
                with stream, target.open("wb") as out:
                    shutil.copyfileobj(stream, out)
            count += 1
    return count


def download_oprb_test(
    data_root: Path,
    categories: Sequence[str] = OPRB_CATEGORIES,
    repo_id: str = OPRB_REPO_ID,
) -> Path:
    """Download and extract ONLY test/{text,nontext}/{img,gt}.tar.gz (strict fair evaluation)."""
    from huggingface_hub import hf_hub_download

    data_root = Path(data_root)
    for category in categories:
        if category not in EXPECTED_COUNTS:
            raise ValueError(f"Unknown OPRB category: {category}")
        expected = EXPECTED_COUNTS[category]
        for kind, suffix in (("img", ".jpg"), ("gt", ".txt")):
            target_dir = data_root / category / kind
            existing = list(target_dir.glob(f"*{suffix}")) if target_dir.exists() else []
            if len(existing) >= expected:
                print(f"[REUSE] {category}/{kind}: {len(existing):,} files")
                continue
            repo_path = f"test/{category}/{kind}.tar.gz"
            print(f"[DOWNLOAD] {repo_id}/{repo_path} ...")
            tar_path = hf_hub_download(
                repo_id=repo_id, repo_type="dataset", filename=repo_path
            )
            extracted = extract_flat(tar_path, target_dir, suffix)
            print(f"  -> {category}/{kind}: {extracted:,} {suffix} files at {target_dir}")
    return data_root


_DENSITY_RE = re.compile(r"^\d+p\d+pct$")
STATS_VERSION = 2  # bump whenever parsing/statistics change, so stale dataset_stats.json is rebuilt


def parse_occlusion_metadata(stem: str) -> Dict[str, str]:
    """Parse OPRB filename: OcclusionType__density__batchId.tar_arXivId...

    `Sim__<batch>...` and `Through_Stamp__<batch>...` test files have no density segment;
    they get density "n/a" instead of the paper id being mistaken for a density.
    """
    parts = stem.split("__", 2)
    occ_type = parts[0] if parts else "unknown"
    raw_density = parts[1] if (len(parts) > 2 and _DENSITY_RE.match(parts[1])) else NO_DENSITY_LABEL
    occ_group = OCCLUSION_GROUP_MAP.get(occ_type, "Other")
    density_label = DENSITY_LABEL_MAP.get(raw_density, raw_density)
    return {
        "occlusion_type": occ_type,
        "occlusion_group": occ_group,
        "occlusion_density": raw_density,
        "occlusion_density_label": density_label,
    }


def collect_test_pairs(
    data_root: Path,
    categories: Sequence[str] = OPRB_CATEGORIES,
    max_samples_per_category: Optional[int] = None,
    random_seed: int = 42,
) -> List[dict]:
    """Pair test images with GT txt files in deterministic order."""
    data_root = Path(data_root)
    pairs: List[dict] = []
    for category in categories:
        image_dir = data_root / category / "img"
        gt_dir = data_root / category / "gt"
        images = {p.stem: p for p in image_dir.glob("*.jpg")}
        gts = {p.stem: p for p in gt_dir.glob("*.txt")}
        common = sorted(images.keys() & gts.keys())
        print(
            f"[PAIRS] {category}: images={len(images):,}, gt={len(gts):,}, paired={len(common):,}"
        )
        if not common:
            raise RuntimeError(
                f"No paired files found in {image_dir} and {gt_dir}. Download OPRB test set first."
            )
        if max_samples_per_category is not None:
            rng = random.Random(random_seed)
            common = sorted(rng.sample(common, min(max_samples_per_category, len(common))))
        for stem in common:
            pairs.append(
                {
                    "category": category,
                    "sample_id": stem,
                    "image_path": str(images[stem]),
                    "gt_path": str(gts[stem]),
                    **parse_occlusion_metadata(stem),
                }
            )
    return pairs


def build_stratified_latency_subset(
    pairs: List[dict],
    total_samples: int = 300,
    seed: int = 42,
) -> List[str]:
    """Create a deterministic stratified sample_id list covering category x occlusion_type x density.

    Every model benchmarks standardized single-image latency (batch=1) and Peak VRAM on
    this exact subset on the same GPU so Efficiency Analysis is 100% apples-to-apples.
    """
    rng = random.Random(seed)
    buckets: Dict[tuple, List[str]] = defaultdict(list)
    for p in pairs:
        key = (p["category"], p["occlusion_type"], p["occlusion_density"])
        buckets[key].append(p["sample_id"])

    sorted_keys = sorted(buckets.keys())
    if not sorted_keys:
        return []

    n_buckets = len(sorted_keys)
    per_bucket = max(1, total_samples // n_buckets)
    selected: List[str] = []
    leftovers: List[str] = []

    for k in sorted_keys:
        items = sorted(buckets[k])
        rng.shuffle(items)
        take = min(per_bucket, len(items))
        selected.extend(items[:take])
        leftovers.extend(items[take:])

    if len(selected) < total_samples and leftovers:
        rng.shuffle(leftovers)
        selected.extend(leftovers[: total_samples - len(selected)])

    return sorted(selected[:total_samples])


def compute_dataset_statistics(
    pairs: List[dict],
    output_dir: Path,
    inspect_image_dims: bool = True,
) -> dict:
    """Compute publication-grade Dataset Statistics for Section 2 of the report."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    df = pd.DataFrame(pairs)
    word_counts: List[int] = []
    char_counts: List[int] = []
    docbank_cat_counter: Counter = Counter()
    pages_with_equation = 0
    pages_with_table = 0
    widths: List[int] = []
    heights: List[int] = []

    for p in tqdm(pairs, desc="Computing OPRB Dataset Statistics"):
        recs = read_gt_records(p["gt_path"])
        tokens = [r["token"] for r in recs]
        text = " ".join(tokens)
        word_counts.append(len(tokens))
        char_counts.append(len(text))

        page_cats = set()
        for r in recs:
            cat = r["category"]
            if cat:
                docbank_cat_counter[cat] += 1
                page_cats.add(cat.lower())
        if "equation" in page_cats:
            pages_with_equation += 1
        if "table" in page_cats:
            pages_with_table += 1

        if inspect_image_dims:
            with Image.open(p["image_path"]) as im:
                w, h = im.size
                widths.append(w)
                heights.append(h)

    df["gt_tokens"] = word_counts
    df["gt_chars"] = char_counts

    by_cat = df.groupby("category").agg(
        pages=("sample_id", "count"),
        mean_tokens=("gt_tokens", "mean"),
        median_tokens=("gt_tokens", "median"),
        std_tokens=("gt_tokens", "std"),
        mean_chars=("gt_chars", "mean"),
    )
    by_type = pd.crosstab(df["occlusion_type"], df["category"], margins=True)
    by_density = pd.crosstab(df["occlusion_density_label"], df["category"], margins=True)
    by_group = pd.crosstab(df["occlusion_group"], df["category"], margins=True)
    type_x_density = pd.crosstab(df["occlusion_type"], df["occlusion_density_label"], margins=True)

    stats = {
        "stats_version": STATS_VERSION,
        "total_pages": int(len(df)),
        "category_counts": df["category"].value_counts().to_dict(),
        "occlusion_group_counts": df["occlusion_group"].value_counts().to_dict(),
        "occlusion_type_counts": df["occlusion_type"].value_counts().to_dict(),
        "occlusion_density_counts": df["occlusion_density_label"].value_counts().to_dict(),
        "tokens_per_page": {
            "mean": float(np.mean(word_counts)),
            "std": float(np.std(word_counts)),
            "median": float(np.median(word_counts)),
            "min": int(np.min(word_counts)),
            "p25": float(np.percentile(word_counts, 25)),
            "p75": float(np.percentile(word_counts, 75)),
            "max": int(np.max(word_counts)),
        },
        "chars_per_page": {
            "mean": float(np.mean(char_counts)),
            "std": float(np.std(char_counts)),
            "median": float(np.median(char_counts)),
            "min": int(np.min(char_counts)),
            "max": int(np.max(char_counts)),
        },
        "docbank_token_categories": dict(docbank_cat_counter.most_common()),
        "pages_with_equation": int(pages_with_equation),
        "pages_with_equation_pct": float(100.0 * pages_with_equation / max(1, len(df))),
        "pages_with_table": int(pages_with_table),
        "pages_with_table_pct": float(100.0 * pages_with_table / max(1, len(df))),
        "n_pages_empty_gt": int(sum(1 for n in word_counts if n == 0)),
        "n_tiny_images_lt_64px": int(sum(1 for w, h in zip(widths, heights) if min(w, h) < 64)),
        "image_dimensions": {
            "width_median": int(np.median(widths)) if widths else 0,
            "height_median": int(np.median(heights)) if heights else 0,
            "width_min_max": [int(min(widths)), int(max(widths))] if widths else [0, 0],
            "height_min_max": [int(min(heights)), int(max(heights))] if heights else [0, 0],
            "unique_resolutions_top5": Counter(zip(widths, heights)).most_common(5)
            if widths
            else [],
        },
    }

    (output_dir / "dataset_stats.json").write_text(
        json.dumps(stats, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    by_cat.to_csv(output_dir / "dataset_by_category.csv")
    by_type.to_csv(output_dir / "dataset_by_occlusion_type.csv")
    by_density.to_csv(output_dir / "dataset_by_density.csv")
    by_group.to_csv(output_dir / "dataset_by_occlusion_group.csv")
    type_x_density.to_csv(output_dir / "dataset_type_x_density.csv")
    return stats


def render_occlusion_showcase(
    pairs: List[dict],
    output_path: Path,
    prefer_category: str = "text",
    seed: int = 42,
) -> Optional[Path]:
    """Render a clean 2x3 visual grid showing one sample per OPRB occlusion type."""
    import matplotlib.pyplot as plt

    rng = random.Random(seed)
    ordered_types = [
        "Through_Stamp",
        "Through_Dust",
        "Black_Ink",
        "Sim",
        "White_Whitener",
        "White_Burnt",
    ]
    by_type: Dict[str, List[dict]] = defaultdict(list)
    for p in pairs:
        if p["category"] == prefer_category:
            by_type[p["occlusion_type"]].append(p)
    if not by_type:
        for p in pairs:
            by_type[p["occlusion_type"]].append(p)

    chosen_types = [t for t in ordered_types if t in by_type]
    for t in sorted(by_type.keys()):
        if t not in chosen_types:
            chosen_types.append(t)
    chosen_types = chosen_types[:6]
    if not chosen_types:
        return None

    fig, axes = plt.subplots(2, 3, figsize=(9.0, 7.2))
    axes_flat = axes.flatten()
    for ax in axes_flat:
        ax.axis("off")

    for idx, occ_type in enumerate(chosen_types):
        candidates = sorted(by_type[occ_type], key=lambda x: x["sample_id"])
        # Prefer higher density (2p0pct / 3p0pct) so occlusion is visually clear in print
        high_density = [c for c in candidates if "2p0" in c["occlusion_density"] or "3p0" in c["occlusion_density"]]
        sample = rng.choice(high_density or candidates)
        with Image.open(sample["image_path"]) as im:
            img = im.convert("RGB")
        axes_flat[idx].imshow(img)
        group = sample["occlusion_group"]
        dens = sample["occlusion_density_label"]
        axes_flat[idx].set_title(
            f"{occ_type.replace('_', ' ')}\n({group} · {dens})",
            fontsize=9.5,
            fontweight="bold",
            pad=4,
        )
        for spine in axes_flat[idx].spines.values():
            spine.set_visible(True)
            spine.set_color("#cccccc")
            spine.set_linewidth(0.8)

    plt.tight_layout(pad=0.8)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=220, bbox_inches="tight")
    if output_path.suffix.lower() != ".png":
        fig.savefig(output_path.with_suffix(".png"), dpi=180, bbox_inches="tight")
    plt.close(fig)
    return output_path
