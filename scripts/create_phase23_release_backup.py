"""
MICROCOUNT AI — Phase 23 Project Backup & Release Manifest Generator
Produces:
1. backup/RELEASE_MANIFEST_PHASE23.json
2. backup/MICROCOUNT_AI_PHASE23_BACKUP.zip (excluding caches, node_modules, .git, etc.)
"""

import os
import sys
import json
import time
import zipfile
import hashlib
from pathlib import Path
import importlib.metadata as md

BASE_DIR = Path(__file__).resolve().parent.parent
BACKUP_DIR = BASE_DIR / "backup"
BACKUP_DIR.mkdir(exist_ok=True)

def compute_sha256(filepath: Path) -> str:
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def gather_models_info():
    models_dir = BASE_DIR / "models"
    models_info = {}
    for p in sorted(models_dir.rglob("*")):
        if p.is_file() and p.suffix.lower() in [".pt", ".onnx", ".json", ".yaml"]:
            rel = str(p.relative_to(BASE_DIR)).replace("\\", "/")
            models_info[rel] = {
                "size_bytes": p.stat().st_size,
                "size_mb": round(p.stat().st_size / (1024 * 1024), 2),
                "sha256": compute_sha256(p)
            }
    return models_info

def gather_config_files():
    configs = [
        "vite.config.js",
        "package.json",
        "tailwind.config.js",
        "postcss.config.js",
        "index.html",
        "models/model_registry.json",
        "models/yolo11n_p2_microscopy.yaml",
        "backend/main.py",
        "backend/preprocessor.py",
        "backend/measurement.py"
    ]
    cfg_info = {}
    for c in configs:
        p = BASE_DIR / c
        if p.exists():
            cfg_info[c] = {
                "size_bytes": p.stat().st_size,
                "sha256": compute_sha256(p)
            }
    return cfg_info

def gather_datasets_info():
    data_dir = BASE_DIR / "data"
    manifest = {}
    if data_dir.exists():
        for d in sorted(data_dir.rglob("*")):
            if d.is_dir():
                images = [f for f in d.glob("*") if f.is_file() and f.suffix.lower() in [".png", ".jpg", ".jpeg", ".tif"]]
                if images:
                    rel = str(d.relative_to(BASE_DIR)).replace("\\", "/")
                    manifest[rel] = {
                        "image_count": len(images),
                        "sample_images": [f.name for f in images[:5]]
                    }
    return manifest

def gather_dependencies():
    py_pkgs = ["torch", "torchvision", "ultralytics", "onnx", "onnxruntime", "fastapi", "uvicorn", "opencv-python", "numpy", "pytest", "scipy"]
    py_deps = {}
    for pkg in py_pkgs:
        try:
            py_deps[pkg] = md.version(pkg)
        except Exception:
            py_deps[pkg] = "not installed"

    node_deps = {
        "react": "^18.3.1",
        "react-dom": "^18.3.1",
        "three": "^0.170.0",
        "lucide-react": "^1.16.0",
        "clsx": "^2.1.1",
        "tailwind-merge": "^2.5.4",
        "vite": "^5.4.11",
        "tailwindcss": "^3.4.15"
    }

    return {
        "python_version": sys.version,
        "python_packages": py_deps,
        "node_packages": node_deps
    }

def create_manifest():
    pkg_json = json.loads((BASE_DIR / "package.json").read_text(encoding="utf-8"))
    reg_json = json.loads((BASE_DIR / "models/model_registry.json").read_text(encoding="utf-8"))

    manifest = {
        "project_name": "MICROCOUNT AI",
        "project_version": pkg_json.get("version", "1.0.0"),
        "release_phase": "Phase 23 — Final Academic Demonstration & Release Freeze",
        "freeze_timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "current_production_model_designation": {
            "active_model_id": reg_json.get("active_model", "microcount_yolo_trained"),
            "architecture": "YOLO11-Nano (2.58M Parameters, 100 Layers)",
            "checkpoint_pt": "models/microcount_yolo_trained.pt",
            "checkpoint_onnx": "models/microcount_yolo_trained.onnx",
            "pt_sha256": compute_sha256(BASE_DIR / "models/microcount_yolo_trained.pt"),
            "onnx_sha256": compute_sha256(BASE_DIR / "models/microcount_yolo_trained.onnx"),
            "governance_status": "Production Baseline (ONNX v1.1.0-trained)",
            "benchmark_qualification": "Synthetic Benchmark v1.0: mAP@50 = 26.8% | Precision = 97.1% | Recall = 9.9%"
        },
        "laboratory_reference_model": {
            "model_id": "microcount_yolo_real_v3_robust",
            "checkpoint_pt": "models/microcount_yolo_real_v3_robust.pt",
            "checkpoint_onnx": "models/microcount_yolo_real_v3_robust.onnx",
            "pt_sha256": compute_sha256(BASE_DIR / "models/microcount_yolo_real_v3_robust.pt"),
            "governance_status": "Laboratory Candidate (Cornell PEESE + Hard Negatives Mining)"
        },
        "experimental_gpu_candidate": {
            "model_id": "microcount_yolo11n_p2_gpu_trained",
            "architecture": "YOLO11n-P2 (2.66M Parameters, 4 Detection Heads: P2/P3/P4/P5)",
            "checkpoint_pt": "models/microcount_yolo11n_p2_gpu_trained.pt",
            "checkpoint_onnx": "models/microcount_yolo11n_p2_gpu_trained.onnx",
            "pt_sha256": compute_sha256(BASE_DIR / "models/microcount_yolo11n_p2_gpu_trained.pt"),
            "onnx_sha256": compute_sha256(BASE_DIR / "models/microcount_yolo11n_p2_gpu_trained.onnx"),
            "training_run": "100-epoch RTX 4050 GPU Local Run (Phase 20)",
            "qualification_status": "Qualified on Locked Test Set (5.12% mAP50); Production Promotion Rejected"
        },
        "experimental_high_recall_candidate": {
            "model_id": "microcount_yolo_hard_negative",
            "checkpoint_pt": "models/microcount_yolo_hard_negative.pt",
            "pt_sha256": compute_sha256(BASE_DIR / "models/microcount_yolo_hard_negative.pt"),
            "qualification_status": "Experimental High-Recall Candidate (Preserved Reference)"
        },
        "models_catalog": gather_models_info(),
        "configuration_files": gather_config_files(),
        "dependencies": gather_dependencies(),
        "datasets_manifest": gather_datasets_info()
    }

    manifest_path = BACKUP_DIR / "RELEASE_MANIFEST_PHASE23.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"[OK] Saved release manifest to {manifest_path}")
    return manifest

def create_backup_archive():
    archive_path = BACKUP_DIR / "MICROCOUNT_AI_PHASE23_BACKUP.zip"
    print(f"[INIT] Creating clean release archive at {archive_path}...")

    exclude_dirs = {
        "node_modules",
        ".git",
        "__pycache__",
        ".pytest_cache",
        "dist",
        "backup",
        "venv_gpu",
        "venv",
        ".venv",
        "tmp_peese",
        "tmp_tree"
    }
    exclude_extensions = {".pyc", ".pyo", ".pyd", ".log"}

    added_files = 0
    with zipfile.ZipFile(archive_path, "w", zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(BASE_DIR):
            # Prune excluded directories
            dirs[:] = [d for d in dirs if d not in exclude_dirs and not d.startswith(".git")]

            for file in files:
                if any(file.endswith(ext) for ext in exclude_extensions):
                    continue
                full_path = Path(root) / file
                rel_path = full_path.relative_to(BASE_DIR)
                zipf.write(full_path, arcname=str(rel_path))
                added_files += 1

    size_mb = archive_path.stat().st_size / (1024 * 1024)
    sha256 = compute_sha256(archive_path)
    print(f"[OK] Archive complete: {added_files} files packaged ({size_mb:.2f} MB, SHA-256: {sha256})")
    return archive_path, size_mb, sha256

if __name__ == "__main__":
    manifest = create_manifest()
    archive_path, size_mb, sha256 = create_backup_archive()
    print("\n=== PHASE 23 BACKUP SUMMARY ===")
    print(f"Project Version: {manifest['project_version']}")
    print(f"Production Model: {manifest['current_production_model_designation']['active_model_id']}")
    print(f"Backup Archive: {archive_path.name} ({size_mb:.2f} MB)")
    print(f"Archive SHA-256: {sha256}")
