#!/usr/bin/env python3
"""One-shot unattended orchestrator for ALL 8 OPRB models using isolated uv venvs.

Designed for molab.marimo.io (NVIDIA RTX Pro 6000, 96 GB VRAM, 12h max session):
  - Creates 3 clean isolated environments under /tmp/oprb_envs/ (zero pip conflicts!).
  - Runs each model in a separate subprocess (100% GPU VRAM cleanup between models).
  - Fault-isolated: if 1 model fails, logs the error and continues the remaining models.
  - Resumable: restores existing JSONL checkpoints (local or optional HF private dataset repo).
  - Fast order: runs fastest models first, optionally accelerates PaddleOCR-VL-1.6 via vLLM server.
  - Ends by running analyze_results.py + build_qualitative.py + packaging lab02_all_results.zip.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

ROOT = Path(__file__).resolve().parents[1]

# Fastest -> heaviest ordering to maximize completed results early
DEFAULT_MODEL_SEQUENCE: List[str] = [
    "tesseract",
    "ppocr_v5",
    "surya",
    "glm_ocr",
    "qwen2_5_vl_3b",
    "deepseek_ocr_2",
    "qwen3_vl_4b",
    "paddleocr_vl_1_6",
]

CORE_PKGS = [
    "huggingface_hub>=0.30.0",
    "jiwer>=3.0.0",
    "pandas>=2.0.0",
    "numpy>=1.26.0",
    "matplotlib>=3.8.0",
    "Pillow>=10.0.0",
    "tqdm>=4.66.0",
]

# Surya >= 0.20 became a thin client that needs Docker/Podman + NVIDIA Container Toolkit to
# spawn its own vLLM server (unavailable inside molab) and returns `.blocks` instead of
# `.text_lines`. 0.17.1 is the last release with the local PyTorch
# FoundationPredictor/DetectionPredictor/RecognitionPredictor API used by surya_runner.py.
# transformers 4.x refuses huggingface_hub >= 1.0 at import time (smoke test: found 2.5.0)
SURYA_PKGS = ["surya-ocr==0.17.1", "transformers>=4.56.1,<5", "huggingface_hub>=0.34.0,<1.0"]

# Imports surya + transformers exactly like surya_runner.py and prints which huggingface_hub
# is really picked up (and from where), so a shadowing package is visible in the log.
_SURYA_IMPORT_CHECK = (
    "import importlib.metadata as m, huggingface_hub as h; "
    "print('huggingface_hub', m.version('huggingface-hub'), h.__file__); "
    "from surya.detection import DetectionPredictor; "
    "from surya.foundation import FoundationPredictor; "
    "from surya.recognition import RecognitionPredictor; "
    "print('surya imports OK')"
)


def verify_surya_env(py: Path) -> List[str]:
    """Return the interpreter flags that make env_surya import cleanly ([] or ['-I']).

    `-I` (isolated mode) ignores PYTHON* variables, user site-packages and the script dir,
    which protects the venv from packages leaking in from the notebook's environment.
    """
    proc = None
    for flags in ([], ["-I"]):
        proc = subprocess.run([str(py), *flags, "-c", _SURYA_IMPORT_CHECK], capture_output=True, text=True)
        out = (proc.stdout + proc.stderr).strip()
        print(f"[CHECK] env_surya imports (flags={flags or 'none'}): rc={proc.returncode}", flush=True)
        print(out[-1500:], flush=True)
        if proc.returncode == 0:
            return flags
    last = ((proc.stderr or proc.stdout).strip().splitlines() or ["unknown error"])[-1]
    raise RuntimeError(f"env_surya import check failed: {last}")


def _run_cmd(
    cmd: List[str],
    env: Optional[dict] = None,
    check: bool = True,
    cwd: Optional[Path] = None,
) -> subprocess.CompletedProcess:
    print(f"\n$ {' '.join(cmd)}", flush=True)
    return subprocess.run(cmd, env=env, check=check, cwd=str(cwd) if cwd else None)


def _find_uv() -> Optional[str]:
    return shutil.which("uv")


def _venv_python(venv_dir: Path) -> Path:
    return venv_dir / "bin" / "python"


def _pip_install(
    venv_dir: Path,
    pkgs: List[str],
    extra_args: Optional[List[str]] = None,
    torch_backend_auto: bool = False,
) -> None:
    """Install packages into an isolated venv (uv when available, pip otherwise).

    torch_backend_auto=True lets uv pick the PyTorch wheel matching the installed NVIDIA
    driver (the install method recommended by vLLM, important on Blackwell GPUs such as the
    RTX Pro 6000). Older uv builds without --torch-backend fall back to a plain install.
    """
    uv = _find_uv()
    py = str(_venv_python(venv_dir))
    extra = extra_args or []
    if uv:
        cmd = [uv, "pip", "install", "--python", py, *extra, *pkgs]
        if torch_backend_auto:
            try:
                _run_cmd([*cmd[:3], "--torch-backend", "auto", *cmd[3:]], check=True)
                return
            except subprocess.CalledProcessError:
                print("[WARN] uv --torch-backend auto failed; retrying plain install...", flush=True)
    else:
        cmd = [py, "-m", "pip", "install", "-q", *extra, *pkgs]
    _run_cmd(cmd, check=True)


def _git(repo_dir: Path, *args: str) -> str:
    """Run git in repo_dir; return stdout stripped, or '' on any failure (never raises)."""
    try:
        proc = subprocess.run(["git", "-C", str(repo_dir), *args], capture_output=True, text=True, timeout=120)
        return proc.stdout.strip() if proc.returncode == 0 else ""
    except Exception:
        return ""


def _pip_uninstall(venv_dir: Path, pkgs: List[str]) -> None:
    """Best-effort uninstall from an isolated venv (missing packages are not an error)."""
    uv = _find_uv()
    py = str(_venv_python(venv_dir))
    if uv:
        cmd = [uv, "pip", "uninstall", "--python", py, *pkgs]
    else:
        cmd = [py, "-m", "pip", "uninstall", "-y", *pkgs]
    _run_cmd(cmd, check=False)


def _ensure_venv(venv_dir: Path, python_spec: str = "3.12") -> Path:
    py = _venv_python(venv_dir)
    if py.exists():
        return py
    venv_dir.parent.mkdir(parents=True, exist_ok=True)
    uv = _find_uv()
    if uv:
        # Try requested Python first, fall back to current interpreter
        proc = subprocess.run(
            [uv, "venv", "--python", python_spec, str(venv_dir)],
            check=False,
        )
        if proc.returncode != 0:
            _run_cmd([uv, "venv", str(venv_dir)], check=True)
    else:
        _run_cmd([sys.executable, "-m", "venv", str(venv_dir)], check=True)
    return py


def ensure_env_vllm(envs_root: Path) -> Path:
    venv_dir = envs_root / "env_vllm"
    marker = venv_dir / ".ready_vllm_v2"
    py = _ensure_venv(venv_dir)
    if not marker.exists():
        print("\n=== Setting up isolated env_vllm (vLLM + Transformers + Core) ===", flush=True)
        _pip_install(
            venv_dir,
            CORE_PKGS
            + [
                "vllm>=0.10.0",
                "transformers>=4.53.0",
                "accelerate>=1.0.0",
                "qwen-vl-utils>=0.0.10",
                "openai>=1.40.0",
                "pytesseract>=0.3.13",
                "einops>=0.8.0",
                "addict>=2.4.0",
                "easydict>=1.10",
            ],
            torch_backend_auto=True,
        )
        marker.write_text("ok\n", encoding="utf-8")
    return py


def ensure_env_paddle(envs_root: Path) -> Path:
    venv_dir = envs_root / "env_paddle"
    # Versioned marker forces reinstall over any earlier CPU-only fallback env
    marker = venv_dir / ".ready_paddle_gpu_v2"
    py = _ensure_venv(venv_dir)
    if not marker.exists():
        print("\n=== Setting up isolated env_paddle (PaddlePaddle GPU + PaddleOCR 3.6+) ===", flush=True)
        _pip_install(venv_dir, CORE_PKGS + ["safetensors>=0.4.5", "openai>=1.40.0"])
        has_gpu = shutil.which("nvidia-smi") is not None
        uv = _find_uv()
        # Try Blackwell CUDA 12.9 first, then CUDA 12.6, always allowing PyPI for transitive deps!
        installed_gpu = False
        if has_gpu:
            for idx_url in (
                "https://www.paddlepaddle.org.cn/packages/stable/cu129/",
                "https://www.paddlepaddle.org.cn/packages/stable/cu126/",
            ):
                extra = ["--index-url", idx_url, "--extra-index-url", "https://pypi.org/simple"]
                if uv:
                    extra.extend(["--index-strategy", "unsafe-best-match"])
                # Remove the wheel from a previous attempt, else this index is never used
                _pip_uninstall(venv_dir, ["paddlepaddle-gpu", "paddlepaddle"])
                try:
                    _pip_install(venv_dir, ["paddlepaddle-gpu"], extra_args=extra)
                    chk = subprocess.run(
                        [
                            str(py),
                            "-c",
                            "import paddle; ok = paddle.is_compiled_with_cuda() and paddle.device.cuda.device_count() > 0; "
                            "print('Paddle CUDA check:', paddle.__version__, 'cuda=', ok); raise SystemExit(0 if ok else 1)",
                        ],
                        check=False,
                    )
                    if chk.returncode == 0:
                        installed_gpu = True
                        break
                    print(f"[WARN] paddlepaddle-gpu from {idx_url} did not see CUDA; trying next index...", flush=True)
                except subprocess.CalledProcessError:
                    print(f"[WARN] paddlepaddle-gpu install failed for {idx_url}, trying fallback...", flush=True)
        if not installed_gpu:
            if has_gpu:
                print("[WARN] Falling back to CPU paddlepaddle despite GPU present (Paddle models will be slower).", flush=True)
            # Both wheels ship the same `paddle/` package: never leave them installed together
            _pip_uninstall(venv_dir, ["paddlepaddle-gpu", "paddlepaddle"])
            _pip_install(venv_dir, ["paddlepaddle"])
        _pip_install(venv_dir, ["paddleocr[doc-parser]>=3.6.0"])
        marker.write_text("ok\n", encoding="utf-8")
    return py


def ensure_env_surya(envs_root: Path) -> Path:
    venv_dir = envs_root / "env_surya"
    # Versioned marker: forces a reinstall over envs created with an unpinned surya-ocr
    marker = venv_dir / ".ready_surya_0171_hub_lt1"
    py = _ensure_venv(venv_dir)
    if not marker.exists():
        print("\n=== Setting up isolated env_surya (Surya OCR 0.17.1, local PyTorch) ===", flush=True)
        _pip_install(venv_dir, CORE_PKGS + SURYA_PKGS, torch_backend_auto=True)
        marker.write_text("ok\n", encoding="utf-8")
    return py


def ensure_tesseract_binary() -> bool:
    """Install the Tesseract 5 binary via apt-get (as root, or via passwordless sudo)."""
    if shutil.which("tesseract") is not None:
        return True
    print("[SETUP] Installing tesseract-ocr system package...", flush=True)
    for prefix in ("", "sudo -n "):
        if prefix and shutil.which("sudo") is None:
            continue
        subprocess.run(
            [
                "bash",
                "-lc",
                f"{prefix}apt-get update -qq && "
                f"{prefix}env DEBIAN_FRONTEND=noninteractive apt-get install -y -qq tesseract-ocr tesseract-ocr-eng",
            ],
            check=False,
        )
        if shutil.which("tesseract") is not None:
            return True
    print(
        "[WARN] Could not install tesseract-ocr (no root / passwordless sudo). "
        "The 'tesseract' model will be skipped; all other models still run.",
        flush=True,
    )
    return False


def _hf_prefix() -> str:
    """Run tag namespacing every HF backup path (set by main(): smoke_test / full_9000)."""
    return os.environ.get("OPRB_HF_BACKUP_PREFIX", "").strip("/")


def _hf_ckpt_path(*parts: str) -> str:
    prefix = _hf_prefix()
    return "/".join(["checkpoints", *([prefix] if prefix else []), *parts])


def preflight_hf_backup(hf_backup_repo: Optional[str]) -> None:
    """Verify HF_TOKEN and auto-create private backup dataset repo upfront (fail-fast warning)."""
    if not hf_backup_repo:
        return
    if not os.environ.get("HF_TOKEN") and not os.environ.get("HUGGING_FACE_HUB_TOKEN"):
        print(
            "[WARN] --hf-backup-repo is set, but HF_TOKEN is NOT in environment! "
            "Add HF_TOKEN in molab Secrets or backups will fail.",
            flush=True,
        )
    try:
        from huggingface_hub import HfApi

        api = HfApi()
        api.create_repo(repo_id=hf_backup_repo, repo_type="dataset", private=True, exist_ok=True)
        print(f"[PREFLIGHT OK] HF backup dataset repo ready: {hf_backup_repo}", flush=True)
    except Exception as exc:
        print(f"[WARN] HF backup preflight check failed ({exc!r}); run will continue with local checkpoints.", flush=True)


def backup_artifacts_to_hf(
    hf_backup_repo: Optional[str],
    local_dir: Path,
    repo_subdir: str,
    patterns: tuple = ("*.json", "summary_*.csv"),
) -> None:
    """Upload lightweight metadata / latency_benchmark / run_config / dataset_stats to HF backup."""
    if not hf_backup_repo or not local_dir.exists():
        return
    try:
        from huggingface_hub import HfApi

        api = HfApi()
        for pat in patterns:
            for p in sorted(local_dir.glob(pat)):
                if p.is_file():
                    api.upload_file(
                        path_or_fileobj=str(p),
                        path_in_repo=_hf_ckpt_path(repo_subdir, p.name),
                        repo_id=hf_backup_repo,
                        repo_type="dataset",
                        commit_message=f"Sync {repo_subdir}/{p.name}",
                    )
    except Exception as exc:
        print(f"[WARN] HF artifact backup failed for {repo_subdir} (non-fatal): {exc!r}", flush=True)


def restore_hf_checkpoints(hf_backup_repo: Optional[str], results_root: Path) -> None:
    """Restore previously uploaded JSONL checkpoints, latency benchmarks, and dataset stats from HF."""
    if not hf_backup_repo:
        return
    try:
        from huggingface_hub import snapshot_download

        print(f"[RESTORE] Checking existing checkpoints in {hf_backup_repo}...", flush=True)
        tmp_dl = Path("/tmp/oprb_hf_restore")
        snapshot_download(
            repo_id=hf_backup_repo,
            repo_type="dataset",
            allow_patterns=[_hf_ckpt_path("**")],
            local_dir=str(tmp_dl),
        )
        ckpt_root = tmp_dl / _hf_ckpt_path()
        if ckpt_root.exists():
            for sub_dir in ckpt_root.iterdir():
                if not sub_dir.is_dir():
                    continue
                target_dir = results_root / sub_dir.name
                target_dir.mkdir(parents=True, exist_ok=True)
                for f in sub_dir.iterdir():
                    if not f.is_file():
                        continue
                    dst = target_dir / f.name
                    if f.suffix == ".jsonl":
                        should_copy = (not dst.exists()) or (f.stat().st_size > dst.stat().st_size)
                    else:
                        should_copy = not dst.exists()
                    if should_copy:
                        shutil.copy2(f, dst)
                        print(f"  -> Restored {sub_dir.name}/{f.name}", flush=True)
    except Exception as exc:
        print(f"[WARN] HF restore skipped (non-fatal): {exc!r}", flush=True)


def _print_log_tail(log_path: Path, n_lines: int = 40) -> None:
    try:
        lines = log_path.read_text(encoding="utf-8", errors="replace").splitlines()
        print(f"----- last {min(n_lines, len(lines))} lines of {log_path} -----", flush=True)
        for line in lines[-n_lines:]:
            print(line, flush=True)
        print("-" * 60, flush=True)
    except Exception:
        pass


def _start_vllm_server_for_paddle_vl(
    vllm_py: Path, port: int = 8123, env: Optional[dict] = None
) -> Optional[subprocess.Popen]:
    """Launch a temporary local vLLM OpenAI server for PaddleOCR-VL-1.6 (per official vLLM recipe)."""
    cmd = [
        str(vllm_py),
        "-m",
        "vllm.entrypoints.openai.api_server",
        "--model",
        "PaddlePaddle/PaddleOCR-VL-1.6",
        "--served-model-name",
        "PaddleOCR-VL-1.6-0.9B",
        "--dtype",
        "bfloat16",
        "--trust-remote-code",
        "--no-enable-prefix-caching",
        "--mm-processor-cache-gb",
        "0",
        # PaddleOCRVL's client sends per-request mm_processor_kwargs; without this flag
        # vLLM >= 0.34 answers every request with HTTP 400 (seen in the smoke test).
        "--trust-request-mm-kwargs",
        "--max-num-batched-tokens",
        "16384",
        "--gpu-memory-utilization",
        "0.60",
        "--host",
        "127.0.0.1",
        "--port",
        str(port),
    ]
    print(f"\n[PADDLE-VL] Starting local vLLM backend on port {port}...", flush=True)
    log_path = Path("/tmp/paddle_vl_vllm_server.log")
    with log_path.open("w", encoding="utf-8") as log_fh:
        proc = subprocess.Popen(cmd, stdout=log_fh, stderr=subprocess.STDOUT, env=env)
    health_url = f"http://127.0.0.1:{port}/health"
    # First launch downloads ~2 GB of weights and captures CUDA graphs: allow up to 15 min.
    deadline = time.time() + 900
    while time.time() < deadline:
        if proc.poll() is not None:
            print(f"[WARN] vLLM server exited early ({proc.returncode}); will use native PaddleOCRVL.", flush=True)
            _print_log_tail(log_path)
            return None
        try:
            with urllib.request.urlopen(health_url, timeout=3) as resp:
                if resp.status == 200:
                    print("[PADDLE-VL] Local vLLM server is healthy!", flush=True)
                    return proc
        except Exception:
            time.sleep(3)
    print("[WARN] vLLM server startup timed out; terminating and falling back to native PaddleOCRVL.", flush=True)
    _print_log_tail(log_path)
    proc.terminate()
    try:
        proc.wait(timeout=30)
    except Exception:
        proc.kill()
    return None


def _model_already_complete(
    model_dir: Path,
    expected_samples: int,
    expect_latency_n: int,
) -> bool:
    """Fast local check so we don't spawn a heavy helper vLLM server for an already-finished model."""
    jsonl_path = model_dir / "per_image_results.jsonl"
    if not jsonl_path.exists():
        return False
    ok_ids = set()
    try:
        with jsonl_path.open("r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                rec = json.loads(line)
                if rec.get("status") == "ok" and rec.get("sample_id"):
                    ok_ids.add(rec["sample_id"])
    except Exception:
        return False
    if len(ok_ids) < expected_samples:
        return False
    if expect_latency_n > 0:
        lat_path = model_dir / "latency_benchmark.json"
        if not lat_path.exists():
            return False
        try:
            lat = json.loads(lat_path.read_text(encoding="utf-8"))
            if int(lat.get("n_bench_samples", -1)) != expect_latency_n or int(lat.get("n_success", 0)) <= 0:
                return False
        except Exception:
            return False
    return True


def package_final_bundle(
    results_root: Path,
    report_dir: Path,
    bundle_zip: Path,
) -> Path:
    """Create one clean downloadable zip (< 1 GB) containing all JSONLs, CSVs, plots, and LaTeX tables."""
    import zipfile

    bundle_zip = Path(bundle_zip)
    bundle_zip.parent.mkdir(parents=True, exist_ok=True)
    if bundle_zip.exists():
        bundle_zip.unlink()

    with zipfile.ZipFile(bundle_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for base, rel_prefix in (
            (results_root, "results"),
            (report_dir / "generated", "report/generated"),
            (report_dir / "figures", "report/figures"),
        ):
            if not base.exists():
                continue
            for p in sorted(base.rglob("*")):
                if not p.is_file():
                    continue
                # Skip redundant per-model .zip archives to keep the master bundle compact
                if p.suffix.lower() == ".zip":
                    continue
                # Same rows as per_image_results.jsonl (which analysis reads): halves the bundle
                if p.name == "per_image_results.csv":
                    continue
                arcname = f"{rel_prefix}/{p.relative_to(base)}"
                zf.write(p, arcname=arcname)

    size_mb = bundle_zip.stat().st_size / (1024 * 1024)
    print(f"\n[BUNDLE READY] {bundle_zip} ({size_mb:.1f} MB)", flush=True)
    return bundle_zip


def main() -> None:
    parser = argparse.ArgumentParser(description="Run all 8 OPRB models end-to-end in isolated uv venvs.")
    parser.add_argument("--models", nargs="+", default=DEFAULT_MODEL_SEQUENCE, choices=DEFAULT_MODEL_SEQUENCE)
    parser.add_argument("--data-root", type=Path, default=Path("/tmp/oprb_test"))
    parser.add_argument("--envs-root", type=Path, default=Path("/tmp/oprb_envs"))
    parser.add_argument("--output-root", type=Path, default=ROOT / "results")
    parser.add_argument("--report-dir", type=Path, default=ROOT / "report")
    parser.add_argument("--bundle-zip", type=Path, default=ROOT / "lab02_all_results.zip")
    parser.add_argument("--max-samples-per-category", type=int, default=None, help="Set e.g. 5 for quick smoke test; omit for ALL 9,000.")
    parser.add_argument("--latency-subset-size", type=int, default=300)
    parser.add_argument("--skip-latency-bench", action="store_true")
    parser.add_argument("--paddle-vl-vllm-server", action="store_true", help="Accelerate PaddleOCR-VL-1.6 via local vLLM server.")
    parser.add_argument("--hf-backup-repo", type=str, default=None)
    parser.add_argument("--hf-backup-every", type=int, default=500)
    parser.add_argument("--dry-run", action="store_true", help="Print execution plan without installing/running.")
    parser.add_argument("--auto-retry-wait-min", type=float, default=30.0,
                        help="If models fail: wait this long for a fix pushed to GitHub, then retry them once (0 = off).")
    parser.add_argument("--auto-retry-ref", type=str, default="main", help="Branch watched for fixes by the auto-retry.")
    args = parser.parse_args()

    # The notebook's own packages must not leak into the isolated venvs: in the smoke test
    # env_surya had huggingface_hub 0.36.2 installed yet imported 2.5.0. Drop variables that
    # inject foreign site-packages for every child process (installers included).
    leaked = {k: os.environ.pop(k) for k in ("PYTHONPATH", "PYTHONHOME", "PYTHONUSERBASE") if k in os.environ}
    os.environ["PYTHONNOUSERSITE"] = "1"
    if leaked:
        print(
            "[ENV] Not passing these to the isolated venvs: "
            + "; ".join(f"{k}={v[:200]}" for k, v in leaked.items()),
            flush=True,
        )

    # Keep Hugging Face / Paddle / Torch model caches on /tmp scratch disk (molab 1GB workspace limit)
    base_env = os.environ.copy()
    base_env.setdefault("HF_HOME", "/tmp/hf_cache")
    base_env.setdefault("PADDLEX_HOME", "/tmp/paddlex_cache")
    base_env.setdefault("PADDLE_HOME", "/tmp/paddle_cache")
    base_env.setdefault("TORCH_HOME", "/tmp/torch_cache")
    base_env.setdefault("TOKENIZERS_PARALLELISM", "false")
    # Separate HF backup namespaces for the smoke test and the full run (also read by
    # io_utils.JsonlCheckpointWriter inside each run_model.py subprocess).
    hf_prefix = (
        "full_9000"
        if args.max_samples_per_category is None
        else f"smoke_{args.max_samples_per_category}_per_cat"
    )
    os.environ["OPRB_HF_BACKUP_PREFIX"] = hf_prefix
    base_env["OPRB_HF_BACKUP_PREFIX"] = hf_prefix

    model_env_map = {
        "tesseract": "vllm",
        "ppocr_v5": "paddle",
        "paddleocr_vl_1_6": "paddle",
        "surya": "surya",
        "glm_ocr": "vllm",
        "deepseek_ocr_2": "vllm",
        "qwen2_5_vl_3b": "vllm",
        "qwen3_vl_4b": "vllm",
    }

    if args.dry_run:
        print("=== ONE-SHOT EXECUTION PLAN (DRY RUN) ===")
        print(f"Data root:    {args.data_root}")
        print(f"Envs root:    {args.envs_root}")
        print(f"Output root:  {args.output_root}")
        print(f"Max samples:  {args.max_samples_per_category or 'ALL 9,000'}")
        print(f"Latency bench:{not args.skip_latency_bench} ({args.latency_subset_size} pages)")
        for idx, m in enumerate(args.models, 1):
            print(f"  {idx}. {m:18s} -> isolated env_{model_env_map[m]}")
        print(f"Final bundle: {args.bundle_zip}")
        return

    t_global = time.perf_counter()
    args.output_root.mkdir(parents=True, exist_ok=True)
    status_log: Dict[str, dict] = {
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "models_requested": args.models,
        "max_samples_per_category": args.max_samples_per_category,
        "steps": {},
    }
    status_path = args.output_root / "run_all_status.json"

    def _save_status() -> None:
        status_log["elapsed_total_min"] = round((time.perf_counter() - t_global) / 60.0, 2)
        status_log["updated_utc"] = datetime.now(timezone.utc).isoformat()
        status_path.write_text(json.dumps(status_log, indent=2), encoding="utf-8")
        # Mirror status + notebook log to HF after every step: molab only persists sidebar
        # uploads, so this is what survives a 12h cut-off and what remote monitoring reads.
        backup_artifacts_to_hf(args.hf_backup_repo, args.output_root, "_run", patterns=("run_all_status.json",))
        backup_artifacts_to_hf(args.hf_backup_repo, args.output_root.parent, "_run", patterns=("run_all.log",))

    # Pre-flight HF backup repo check & restore any previous checkpoints before starting
    preflight_hf_backup(args.hf_backup_repo)
    restore_hf_checkpoints(args.hf_backup_repo, args.output_root)

    # 1. Core + vLLM environment (also runs prepare_dataset, tesseract, analyze_results)
    t_env = time.perf_counter()
    try:
        py_vllm = ensure_env_vllm(args.envs_root)
    except Exception as exc:
        status_log["steps"]["env_vllm"] = {"status": "failed", "error": repr(exc)}
        _save_status()
        raise
    status_log["steps"]["env_vllm"] = {
        "status": "ok",
        "elapsed_min": round((time.perf_counter() - t_env) / 60.0, 2),
    }
    _save_status()

    # 2. Step 0: Download OPRB test set & compute Dataset Statistics + latency_subset.json
    print("\n================ STEP 0: OPRB DATASET & STATS ================", flush=True)
    t0 = time.perf_counter()
    prep_cmd = [
        str(py_vllm),
        str(ROOT / "scripts" / "prepare_dataset.py"),
        "--data-root",
        str(args.data_root),
        "--output-dir",
        str(args.output_root / "dataset_stats"),
        "--figure-dir",
        str(args.report_dir / "figures"),
        "--latency-subset-size",
        str(args.latency_subset_size),
    ]
    try:
        _run_cmd(prep_cmd, env=base_env, check=True)
    except Exception as exc:
        status_log["steps"]["prepare_dataset"] = {"status": "failed", "error": repr(exc)}
        _save_status()
        raise
    status_log["steps"]["prepare_dataset"] = {
        "status": "ok",
        "elapsed_min": round((time.perf_counter() - t0) / 60.0, 2),
    }
    backup_artifacts_to_hf(
        args.hf_backup_repo,
        args.output_root / "dataset_stats",
        "dataset_stats",
        patterns=("*.json", "*.csv"),
    )
    _save_status()

    # Lazy env creation only for environments actually needed by selected models.
    # A failed optional env (paddle / surya) or a missing tesseract binary only skips the
    # affected models instead of aborting the whole unattended 8-model run.
    env_pythons: Dict[str, Path] = {"vllm": py_vllm}
    env_flags: Dict[str, List[str]] = {}
    env_errors: Dict[str, str] = {}
    for group, setup_fn in (("paddle", ensure_env_paddle), ("surya", ensure_env_surya)):
        if not any(model_env_map[m] == group for m in args.models):
            continue
        t_env = time.perf_counter()
        try:
            py_env = setup_fn(args.envs_root)
            if group == "surya":
                env_flags["surya"] = verify_surya_env(py_env)
            env_pythons[group] = py_env  # only after the env is known to work
            status_log["steps"][f"env_{group}"] = {
                "status": "ok",
                "elapsed_min": round((time.perf_counter() - t_env) / 60.0, 2),
            }
        except Exception as exc:
            env_errors[group] = repr(exc)
            print(f"[FAILED] env_{group} setup failed ({exc!r}); its models will be skipped.", flush=True)
            status_log["steps"][f"env_{group}"] = {"status": "failed", "error": repr(exc)}
        _save_status()
    tesseract_ok = True
    if "tesseract" in args.models:
        tesseract_ok = ensure_tesseract_binary()

    # 3. Run every model sequentially in its own isolated subprocess
    def _run_one(idx: int, total: int, model_key: str, label: str = "MODEL") -> None:
        print(f"\n================ [{idx}/{total}] {label}: {model_key} ================", flush=True)
        t_m = time.perf_counter()
        server_proc = None
        try:
            env_group = model_env_map[model_key]
            if env_group not in env_pythons:
                raise RuntimeError(f"env_{env_group} unavailable: {env_errors.get(env_group, 'setup failed')}")
            if model_key == "tesseract" and not tesseract_ok:
                raise RuntimeError("tesseract binary not installed (apt-get / sudo unavailable)")
            py_exec = env_pythons[env_group]
            cmd = [
                str(py_exec),
                *env_flags.get(env_group, []),
                str(ROOT / "scripts" / "run_model.py"),
                "--model",
                model_key,
                "--data-root",
                str(args.data_root),
                "--output-root",
                str(args.output_root),
                "--skip-download",
                "--no-zip",
                "--no-per-image-csv",
            ]
            if args.max_samples_per_category is not None:
                cmd.extend(["--max-samples-per-category", str(args.max_samples_per_category)])
            if not args.skip_latency_bench:
                cmd.extend(
                    [
                        "--run-latency-bench",
                        "--latency-subset-file",
                        str(args.output_root / "dataset_stats" / "latency_subset.json"),
                        # Same size as the shared subset (and as _model_already_complete expects)
                        "--latency-subset-size",
                        str(args.latency_subset_size),
                    ]
                )
            if args.hf_backup_repo:
                cmd.extend(
                    [
                        "--hf-backup-repo",
                        args.hf_backup_repo,
                        "--hf-backup-every",
                        str(args.hf_backup_every),
                    ]
                )
            if model_key == "paddleocr_vl_1_6" and args.paddle_vl_vllm_server:
                expected_n = (
                    2 * args.max_samples_per_category
                    if args.max_samples_per_category is not None
                    else 9000
                )
                expected_lat = (
                    0
                    if args.skip_latency_bench
                    else min(args.latency_subset_size, expected_n)
                )
                if _model_already_complete(args.output_root / model_key, expected_n, expected_lat):
                    print("[PADDLE-VL] Already complete on disk; skipping helper vLLM server startup.", flush=True)
                else:
                    server_proc = _start_vllm_server_for_paddle_vl(py_vllm, port=8123, env=base_env)
                    if server_proc is not None:
                        cmd.extend(["--server-url", "http://127.0.0.1:8123/v1"])

            try:
                _run_cmd(cmd, env=base_env, check=True)
            except subprocess.CalledProcessError:
                if "--server-url" not in cmd:
                    raise
                # Server path failed: stop the helper server and redo the errored pages with
                # the native PaddleOCRVL backend instead of losing the model entirely.
                print("[PADDLE-VL] vLLM-server run failed; retrying with the native backend...", flush=True)
                if server_proc is not None:
                    server_proc.terminate()
                    try:
                        server_proc.wait(timeout=30)
                    except Exception:
                        server_proc.kill()
                    server_proc = None
                i_url = cmd.index("--server-url")
                _run_cmd(cmd[:i_url] + cmd[i_url + 2 :], env=base_env, check=True)
            backup_artifacts_to_hf(
                args.hf_backup_repo,
                args.output_root / model_key,
                model_key,
                patterns=("latency_benchmark.json", "run_config.json", "summary_*.csv"),
            )
            status_log["steps"][model_key] = {
                "status": "ok",
                "elapsed_min": round((time.perf_counter() - t_m) / 60.0, 2),
            }
        except Exception as exc:
            print(f"[FAILED] {model_key} failed ({exc!r}); continuing with next model!", flush=True)
            status_log["steps"][model_key] = {
                "status": "failed",
                "error": repr(exc),
                "elapsed_min": round((time.perf_counter() - t_m) / 60.0, 2),
            }
        finally:
            if server_proc is not None:
                server_proc.terminate()
                try:
                    server_proc.wait(timeout=15)
                except Exception:
                    server_proc.kill()
            _save_status()

    for idx, model_key in enumerate(args.models, start=1):
        _run_one(idx, len(args.models), model_key)

    # 3b. Self-healing without anyone touching the notebook: wait for a fix pushed to GitHub,
    # update this clone in place (run_model.py / src are re-read by every model subprocess),
    # then retry each failed model once. Retries also happen if no fix arrives (transient errors).
    failed = [m for m in args.models if status_log["steps"].get(m, {}).get("status") == "failed"]
    if failed and args.auto_retry_wait_min > 0:
        repo_dir = ROOT.parents[1]
        head = _git(repo_dir, "rev-parse", "HEAD")
        print(
            f"[AUTO-RETRY] failed: {failed}. Waiting up to {args.auto_retry_wait_min} min for a fix on "
            f"origin/{args.auto_retry_ref} (current {head[:7]}), then retrying them once.",
            flush=True,
        )
        status_log["auto_retry"] = {
            "failed": failed,
            "waiting_since_utc": datetime.now(timezone.utc).isoformat(),
            "head_before": head,
        }
        _save_status()
        deadline = time.time() + args.auto_retry_wait_min * 60
        new_head = ""
        while time.time() < deadline:
            remote = _git(repo_dir, "ls-remote", "origin", args.auto_retry_ref).split()
            if remote and head and remote[0] != head:
                new_head = remote[0]
                break
            time.sleep(60)
        if new_head:
            _git(repo_dir, "fetch", "--depth", "1", "origin", args.auto_retry_ref)
            _git(repo_dir, "checkout", "--force", "FETCH_HEAD")
            print(f"[AUTO-RETRY] code updated {head[:7]} -> {_git(repo_dir, 'rev-parse', 'HEAD')[:7]}", flush=True)
        else:
            print("[AUTO-RETRY] no new commit; retrying with the same code (transient errors).", flush=True)
        status_log["auto_retry"]["head_used"] = _git(repo_dir, "rev-parse", "HEAD")
        for idx, model_key in enumerate(failed, start=1):
            _run_one(idx, len(failed), model_key, label="RETRY")

    # 4. Run cross-model analysis, vector PDF plots, LaTeX tables, and qualitative visual strip
    print("\n================ FINAL STEP: ANALYSIS, PLOTS & LATEX ================", flush=True)
    t_an = time.perf_counter()
    try:
        _run_cmd(
            [
                str(py_vllm),
                str(ROOT / "scripts" / "analyze_results.py"),
                "--results-root",
                str(args.output_root),
                "--analysis-dir",
                str(args.output_root / "analysis"),
                "--report-dir",
                str(args.report_dir),
                "--dataset-stats",
                str(args.output_root / "dataset_stats" / "dataset_stats.json"),
                "--rescore",
            ],
            env=base_env,
            check=True,
        )
        _run_cmd(
            [
                str(py_vllm),
                str(ROOT / "scripts" / "build_qualitative.py"),
                "--candidates",
                str(args.output_root / "analysis" / "qualitative_candidates.json"),
                "--output",
                str(args.report_dir / "figures" / "fig_qualitative_strip.pdf"),
            ],
            env=base_env,
            check=False,
        )
        status_log["steps"]["analysis"] = {
            "status": "ok",
            "elapsed_min": round((time.perf_counter() - t_an) / 60.0, 2),
        }
    except Exception as exc:
        status_log["steps"]["analysis"] = {"status": "failed", "error": repr(exc)}

    # 5. Package single compact bundle ZIP (< 1 GB), including the run logs for diagnosis
    logs_dir = args.output_root / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    for src in (args.output_root.parent / "run_all.log", Path("/tmp/paddle_vl_vllm_server.log")):
        try:
            if src.exists():
                shutil.copy2(src, logs_dir / src.name)
        except Exception as exc:
            print(f"[WARN] could not copy {src} into the bundle: {exc!r}", flush=True)
    bundle = package_final_bundle(args.output_root, args.report_dir, args.bundle_zip)
    status_log["finished_utc"] = datetime.now(timezone.utc).isoformat()
    status_log["bundle_zip"] = str(bundle)
    _save_status()

    # Also upload master bundle to HF backup repo if configured
    if args.hf_backup_repo and bundle.exists():
        try:
            _run_cmd(
                [
                    str(py_vllm),
                    "-c",
                    (
                        "from huggingface_hub import HfApi; "
                        f"HfApi().upload_file(path_or_fileobj={str(bundle)!r}, "
                        f"path_in_repo='bundles/{bundle.name}', "
                        f"repo_id={args.hf_backup_repo!r}, repo_type='dataset')"
                    ),
                ],
                env=base_env,
                check=False,
            )
            print(f"[BACKUP] Uploaded final bundle to {args.hf_backup_repo}/bundles/{bundle.name}", flush=True)
        except Exception as exc:
            print(f"[WARN] Could not upload final bundle to HF: {exc!r}", flush=True)

    print("\n================ ALL DONE ================", flush=True)
    print(json.dumps(status_log, indent=2), flush=True)


if __name__ == "__main__":
    main()
