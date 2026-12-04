"""End-to-end synthetic verification tests for oprb_bench core, checkpointing, and analysis."""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from oprb_bench.analysis import run_full_analysis
from oprb_bench.config import MODEL_ORDER, MODEL_REGISTRY
from oprb_bench.dataset import (
    build_stratified_latency_subset,
    collect_test_pairs,
    compute_dataset_statistics,
    parse_occlusion_metadata,
    render_occlusion_showcase,
)
from oprb_bench.io_utils import JsonlCheckpointWriter, load_completed_ids
from oprb_bench.metrics import compute_dual_metrics, compute_metrics, strip_markup


def test_metrics_match_instructor_notebook() -> None:
    m = compute_metrics("The cat sat", "The cat")
    assert abs(m["wer"] - (1 / 3)) < 1e-9
    assert abs(m["token_precision"] - 1.0) < 1e-9
    assert abs(m["token_recall"] - (2 / 3)) < 1e-9

    md_pred = "# Introduction\n**The** cat sat\n<table><tr><td>123</td></tr></table>"
    gt = "Introduction The cat sat 123"
    dual = compute_dual_metrics(gt, md_pred)
    assert dual["cer"] > dual["plain_cer"]
    assert abs(dual["plain_cer"]) < 1e-9
    assert abs(dual["plain_token_f1"] - 1.0) < 1e-9
    assert strip_markup("<|ref|>text<|/ref|><|det|>[[1,2,3,4]]<|/det|>Hello **world**") == "Hello world"


def test_dataset_and_analysis_pipeline() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        data_root = tmp_path / "oprb_test"
        occ_types = [
            "Through_Stamp",
            "Through_Dust",
            "Black_Ink",
            "Black_Scribble",
            "White_Whitener",
            "White_Burnt",
        ]
        densities = ["0p5pct", "1p0pct", "2p0pct", "3p0pct"]

        # Create synthetic paired OPRB images + 11-column DocBank GT files
        idx = 0
        for cat in ("text", "nontext"):
            (data_root / cat / "img").mkdir(parents=True, exist_ok=True)
            (data_root / cat / "gt").mkdir(parents=True, exist_ok=True)
            for ot in occ_types:
                for d in densities[:2]:
                    stem = f"{ot}__{d}__batch0.tar_2001.00001.gz_paper_{idx}_ori"
                    Image.new("RGB", (200, 260), color=(245, 245, 245)).save(
                        data_root / cat / "img" / f"{stem}.jpg"
                    )
                    gt_lines = [
                        "Neural\t0\t0\t10\t10\t0\t0\t0\t0\tTimes\tparagraph",
                        "models\t12\t0\t22\t10\t0\t0\t0\t0\tTimes\tparagraph",
                        "recover\t24\t0\t34\t10\t0\t0\t0\t0\tTimes\tparagraph",
                        "x=y+1\t36\t0\t46\t10\t0\t0\t0\t0\tCMR\tequation",
                    ]
                    (data_root / cat / "gt" / f"{stem}.txt").write_text(
                        "\n".join(gt_lines) + "\n", encoding="utf-8"
                    )
                    idx += 1

        meta = parse_occlusion_metadata("Black_Scribble__2p0pct__batch1")
        assert meta["occlusion_group"] == "Dark Opaque"
        assert meta["occlusion_density_label"] == "2.0%"

        pairs = collect_test_pairs(data_root)
        assert len(pairs) == 24

        subset = build_stratified_latency_subset(pairs, total_samples=12, seed=42)
        assert len(subset) == 12

        stats_dir = tmp_path / "stats"
        stats = compute_dataset_statistics(pairs, stats_dir)
        assert stats["total_pages"] == 24
        assert stats["pages_with_equation"] == 24

        grid_pdf = render_occlusion_showcase(pairs, tmp_path / "fig_grid.pdf")
        assert grid_pdf is not None and grid_pdf.exists()

        # Simulate results for all 8 models & test resume + analysis + LaTeX generation
        results_root = tmp_path / "results"
        for m_idx, key in enumerate(MODEL_ORDER):
            m_dir = results_root / key
            jsonl_path = m_dir / "per_image_results.jsonl"
            with JsonlCheckpointWriter(jsonl_path) as writer:
                for p in pairs:
                    gt = "Neural models recover x=y+1"
                    if key == "tesseract":
                        pred = "Neura1 mode1s"
                    elif MODEL_REGISTRY[key].outputs_markup:
                        pred = f"# Neural models recover\n$x=y+1$"
                    else:
                        pred = "Neural models recover x=y+1"
                    rec = dict(p)
                    rec.update(
                        {
                            "model_key": key,
                            "status": "ok",
                            "prediction": pred,
                            "ground_truth": gt,
                            "latency_sec": 0.1 * (m_idx + 1),
                            "generated_tokens": 20,
                            "possibly_truncated": False,
                            **compute_dual_metrics(gt, pred),
                        }
                    )
                    writer.append(rec)

            completed = load_completed_ids(jsonl_path)
            assert len(completed) == 24

            (m_dir / "latency_benchmark.json").write_text(
                json.dumps(
                    {
                        "single_img_latency_mean_sec": 0.08 * (m_idx + 1),
                        "peak_vram_gib": 1.2 * (m_idx + 1),
                    }
                ),
                encoding="utf-8",
            )

        analysis_dir = tmp_path / "analysis"
        report_dir = tmp_path / "report"
        tables = run_full_analysis(
            results_root=results_root,
            analysis_dir=analysis_dir,
            report_dir=report_dir,
            dataset_stats_path=stats_dir / "dataset_stats.json",
            rescore=True,
        )
        assert len(tables["overall"]) == 8
        assert (report_dir / "generated" / "table_main.tex").exists()
        assert (report_dir / "generated" / "table_dataset.tex").exists()
        assert (report_dir / "figures" / "fig_robustness_combined.pdf").exists()
        assert (report_dir / "figures" / "fig_pareto_efficiency.pdf").exists()
        assert (analysis_dir / "qualitative_candidates.json").exists()
        facts = (analysis_dir / "report_facts.md").read_text(encoding="utf-8")
        assert "Overall ranking" in facts and "Pareto frontier" in facts
        assert "weights_gib_est" in tables["overall"].columns
        print("ALL SYNTHETIC END-TO-END TESTS PASSED!")


def test_surya_text_extraction_schemas() -> None:
    from types import SimpleNamespace

    from oprb_bench.runners.surya_runner import _extract_surya_text

    v017 = SimpleNamespace(text_lines=[SimpleNamespace(text=" Hello "), SimpleNamespace(text="world")])
    assert _extract_surya_text(v017) == "Hello\nworld"
    assert _extract_surya_text(SimpleNamespace(text_lines=[])) == ""
    v2 = SimpleNamespace(blocks=[SimpleNamespace(html="<p>Hello &amp; <b>world</b></p>")])
    assert _extract_surya_text(v2) == "Hello & world"
    try:
        _extract_surya_text(object())
    except ValueError:
        pass
    else:
        raise AssertionError("unknown Surya schema must raise, not be scored as repr()")


def test_vram_policy() -> None:
    from oprb_bench.runners import create_runner

    qwen = create_runner("qwen2_5_vl_3b")
    qwen.backend = "vllm"
    assert qwen.measure_peak_vram_gib() is None
    assert "not measured" in qwen.vram_measurement_method()
    assert create_runner("tesseract").measure_peak_vram_gib() is None


if __name__ == "__main__":
    test_metrics_match_instructor_notebook()
    test_dataset_and_analysis_pipeline()
    test_surya_text_extraction_schemas()
    test_vram_policy()
