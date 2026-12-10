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
    assert strip_markup("MEASURES 13 (cid:18) (cid:19) It turns") == "MEASURES 13 It turns"
    # Regression: math "<" ... ">" in plain text must survive (the old "<[^>]+>" pattern
    # deleted everything between them); only real HTML/MathML tags are stripped.
    assert strip_markup("an expansion of (R,<) is tame iff a > b") == "an expansion of (R,<) is tame iff a > b"
    assert strip_markup("x<p and q>y") == "x<p and q>y"
    assert strip_markup("game. 32 ##LTLine## ##LTLine## ##LTFigure## Fig. 1") == "game. 32 Fig. 1"
    assert strip_markup('<td colspan="2">A</td><br/>H<sub>2</sub>O <math>x</math>') == "A H 2 O x"
    assert strip_markup('<div style="text-align: center;"><img src="a.jpg" alt="Image" /></div>cap') == "cap"


def test_dataset_and_analysis_pipeline() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        data_root = tmp_path / "oprb_test"
        occ_types = [
            "Through_Stamp",
            "Through_Dust",
            "Black_Ink",
            "Sim",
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
                    # Real OPRB convention: Sim / Through_Stamp names carry no density segment
                    stem = (
                        f"{ot}__1.tar_2001.0000{idx}.gz_paper_{idx}_ori"
                        if ot in ("Sim", "Through_Stamp")
                        else f"{ot}__{d}__1.tar_2001.0000{idx}.gz_paper_{idx}_ori"
                    )
                    Image.new("RGB", (200, 260), color=(245, 245, 245)).save(
                        data_root / cat / "img" / f"{stem}.jpg"
                    )
                    # Real OPRB GT: 10 tab-separated columns, CRLF line endings
                    gt_lines = [
                        "Neural\t0\t0\t10\t10\t0\t0\t0\tTimes\tparagraph",
                        "models\t12\t0\t22\t10\t0\t0\t0\tTimes\tparagraph",
                        "recover\t24\t0\t34\t10\t0\t0\t0\tTimes\tparagraph",
                        "x=y+1\t36\t0\t46\t10\t0\t0\t0\tCMR\tequation",
                    ]
                    (data_root / cat / "gt" / f"{stem}.txt").write_bytes(
                        ("\r\n".join(gt_lines) + "\r\n").encode("utf-8")
                    )
                    idx += 1

        meta = parse_occlusion_metadata("Black_Ink__2p0pct__1.tar_1401.0001.gz_x_3_ori")
        assert meta["occlusion_group"] == "Dark Opaque"
        assert meta["occlusion_density_label"] == "2.0%"
        meta = parse_occlusion_metadata("Sim__11.tar_1701.04874.gz_Cu_NaFeAs_Jan2017_6_ori")
        assert meta["occlusion_type"] == "Sim" and meta["occlusion_group"] == "Dark Opaque"
        assert meta["occlusion_density_label"] == "n/a"
        assert parse_occlusion_metadata("Through_Stamp__110.tar_1507.04766.gz_x_1_ori")["occlusion_density_label"] == "n/a"

        pairs = collect_test_pairs(data_root)
        assert len(pairs) == 24

        subset = build_stratified_latency_subset(pairs, total_samples=12, seed=42)
        assert len(subset) == 12

        stats_dir = tmp_path / "stats"
        stats = compute_dataset_statistics(pairs, stats_dir)
        assert stats["total_pages"] == 24
        assert stats["pages_with_equation"] == 24
        assert stats["n_pages_empty_gt"] == 0
        assert stats["tokens_per_page"]["mean"] == 4.0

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
        assert (report_dir / "figures" / "fig_pareto.pdf").exists()
        assert (analysis_dir / "figures" / "fig_pareto_efficiency_en.pdf").exists()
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


def test_deepseek_eos_and_resume_skip_latency() -> None:
    from oprb_bench.config import get_model_spec
    from oprb_bench.runners.base import BaseModelRunner, PredictionOutput
    from oprb_bench.runners.deepseek_ocr2_runner import _clean_deepseek_text

    assert _clean_deepseek_text("Hello world<｜end▁of▁sentence｜>") == "Hello world"
    assert _clean_deepseek_text("Test<|endoftext|></s> ") == "Test"

    class _CountingDummyRunner(BaseModelRunner):
        def __init__(self) -> None:
            super().__init__(spec=get_model_spec("tesseract"), backend="dummy")
            self.load_calls = 0
            self.pred_calls = 0

        def load(self) -> None:
            self.load_calls += 1

        def predict_one(self, image_path: str) -> PredictionOutput:
            self.pred_calls += 1
            return PredictionOutput(text="Neural models", latency_sec=0.01)

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        img_p = tmp_path / "a.jpg"
        gt_p = tmp_path / "a.txt"
        Image.new("RGB", (64, 64), color=(255, 255, 255)).save(img_p)
        gt_p.write_text(
            "Neural\t0\t0\t1\t1\t0\t0\t0\t0\tT\tparagraph\n"
            "models\t2\t0\t3\t1\t0\t0\t0\t0\tT\tparagraph\n",
            encoding="utf-8",
        )
        samples = [
            {
                "category": "text",
                "sample_id": "Through_Dust__0p5pct__b0",
                "image_path": str(img_p),
                "gt_path": str(gt_p),
                "occlusion_type": "Through_Dust",
                "occlusion_group": "See-Through",
                "occlusion_density": "0p5pct",
                "occlusion_density_label": "0.5%",
            }
        ]
        out_dir = tmp_path / "out"
        r1 = _CountingDummyRunner()
        r1.run_evaluation(
            samples=samples,
            output_dir=out_dir,
            export_zip=False,
            write_per_image_csv=False,
            latency_samples=samples,
        )
        assert r1.load_calls == 1
        assert not (out_dir / "per_image_results.csv").exists()
        assert (out_dir / "latency_benchmark.json").exists()

        # Resume must skip both inference AND latency bench without even loading the model!
        r2 = _CountingDummyRunner()
        r2.run_evaluation(
            samples=samples,
            output_dir=out_dir,
            export_zip=False,
            write_per_image_csv=False,
            latency_samples=samples,
        )
        assert r2.load_calls == 0
        assert r2.pred_calls == 0
        # Pure resume keeps backend metadata from the run that actually loaded the model
        cfg = json.loads((out_dir / "run_config.json").read_text(encoding="utf-8"))
        assert cfg["backend"] == "dummy"

        # A bench measured on a different subset size (e.g. smoke test) must NOT be reused
        r3 = _CountingDummyRunner()
        r3.run_evaluation(
            samples=samples,
            output_dir=out_dir,
            export_zip=False,
            write_per_image_csv=False,
            latency_samples=samples * 2,
        )
        assert r3.load_calls == 1
        assert json.loads((out_dir / "latency_benchmark.json").read_text(encoding="utf-8"))["n_bench_samples"] == 2


if __name__ == "__main__":
    test_metrics_match_instructor_notebook()
    test_dataset_and_analysis_pipeline()
    test_surya_text_extraction_schemas()
    test_vram_policy()
    test_deepseek_eos_and_resume_skip_latency()
