"""
MicroCount AI — Phase 20 Full 100-Epoch GPU Training Script
Target Architecture: YOLO11n-P2 (models/yolo11n_p2_microscopy.yaml)
Dataset: data/real_with_hard_negatives_local.yaml (Train: 84, Val: 21)
Target Hardware: NVIDIA GeForce RTX 4050 Laptop GPU (6 GB VRAM)
Configuration: imgsz=416, batch=1, device=0, workers=0, amp=True, optimizer=AdamW, lr0=0.001, cos_lr=True, warmup=3.0, epochs=100
"""

import sys
import os
import time
import json
import hashlib
import shutil
import torch
from pathlib import Path
from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = BASE_DIR / "models"
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = DATA_DIR / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

YAML_DATA = str((DATA_DIR / "real_with_hard_negatives_local.yaml").resolve()).replace("\\", "/")
YAML_ARCH = str((MODELS_DIR / "yolo11n_p2_microscopy.yaml").resolve()).replace("\\", "/")

def compute_sha256(filepath):
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def verify_cuda_environment():
    print("=" * 70)
    print("ENVIRONMENT & CUDA PRE-TRAINING CHECK")
    print("=" * 70)
    print(f"Python executable: {sys.executable}")
    print(f"PyTorch version:   {torch.__version__}")
    print(f"CUDA available:    {torch.cuda.is_available()}")

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA is not available. Aborting GPU training.")

    device_name = torch.cuda.get_device_name(0)
    total_mem_gb = torch.cuda.get_device_properties(0).total_memory / (1024 ** 3)
    cuda_ver = torch.version.cuda
    print(f"GPU device:        {device_name}")
    print(f"CUDA version:      {cuda_ver}")
    print(f"Total VRAM:        {total_mem_gb:.2f} GB")

    x = torch.randn(1024, 1024, device="cuda")
    print(f"CUDA tensor test:  {x.mean().item():.6f}")
    return {
        "device_name": device_name,
        "total_vram_gb": round(total_mem_gb, 2),
        "cuda_version": cuda_ver,
        "pytorch_version": torch.__version__
    }

def run_full_100e_training():
    print("=" * 70)
    print("STARTING FULL 100-EPOCH YOLO11n-P2 GPU TRAINING")
    print("=" * 70)

    env_info = verify_cuda_environment()

    experiment_dir = REPORTS_DIR / "runs_phase20_p2"
    experiment_name = "p2_full_train_100e"
    save_run_dir = experiment_dir / experiment_name

    print(f"\nArchitecture:    {YAML_ARCH}")
    print(f"Dataset YAML:    {YAML_DATA}")
    print(f"Experiment dir:  {save_run_dir}")
    print("Configuration:   epochs=100, batch=1, imgsz=416, workers=0, amp=True, optimizer=AdamW, cos_lr=True")

    # Clean GPU memory before starting
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats(0)

    start_time = time.time()

    # Initialize model from architecture YAML (from scratch)
    model = YOLO(YAML_ARCH)

    # Launch full training
    results = model.train(
        data=YAML_DATA,
        epochs=100,
        imgsz=416,
        batch=1,
        device=0,
        workers=0,
        optimizer="AdamW",
        lr0=0.001,
        lrf=0.01,
        cos_lr=True,
        warmup_epochs=3.0,
        amp=True,
        cache=False,
        project=str(experiment_dir),
        name=experiment_name,
        exist_ok=True,
        plots=True,
        save=True,
        save_period=10,
        val=True
    )

    total_duration_sec = time.time() - start_time
    peak_vram_mb = torch.cuda.max_memory_allocated(0) / (1024 ** 2)
    peak_vram_res_mb = torch.cuda.max_memory_reserved(0) / (1024 ** 2)

    print("\n" + "=" * 70)
    print("TRAINING RUN COMPLETE")
    print("=" * 70)
    print(f"Total training time: {total_duration_sec:.2f} s ({total_duration_sec / 60:.2f} min)")
    print(f"Peak VRAM allocated: {peak_vram_mb:.1f} MB")
    print(f"Peak VRAM reserved:  {peak_vram_res_mb:.1f} MB")

    # Locate generated checkpoints
    best_weights_src = save_run_dir / "weights" / "best.pt"
    last_weights_src = save_run_dir / "weights" / "last.pt"
    target_best_weights = MODELS_DIR / "microcount_yolo11n_p2_gpu_trained.pt"

    if not best_weights_src.exists():
        raise FileNotFoundError(f"Expected best checkpoint not found at: {best_weights_src}")

    # Copy to target models directory
    shutil.copy2(best_weights_src, target_best_weights)
    print(f"Copied best model to: {target_best_weights}")

    # Compute checksums
    best_sha256 = compute_sha256(target_best_weights)
    last_sha256 = compute_sha256(last_weights_src) if last_weights_src.exists() else None
    print(f"Best checkpoint SHA-256: {best_sha256}")

    # Verify best checkpoint load and run validation on the validation split
    print("\nRunning independent verification validation on canonical validation split...")
    best_model = YOLO(str(target_best_weights))
    val_results = best_model.val(
        data=YAML_DATA,
        imgsz=416,
        batch=1,
        device=0,
        split="val",
        verbose=False
    )

    val_box = val_results.box
    val_metrics = {
        "precision": round(float(val_box.mp) * 100, 2),
        "recall": round(float(val_box.mr) * 100, 2),
        "map50": round(float(val_box.map50) * 100, 2),
        "map50_95": round(float(val_box.map) * 100, 2),
        "class_names": list(best_model.names.values())
    }
    print(f"Validation Metrics from Best Checkpoint:")
    print(f"  Precision: {val_metrics['precision']}%")
    print(f"  Recall:    {val_metrics['recall']}%")
    print(f"  mAP@50:    {val_metrics['map50']}%")
    print(f"  mAP@50-95: {val_metrics['map50_95']}%")

    # Parse full epoch-by-epoch results.csv
    results_csv = save_run_dir / "results.csv"
    epoch_logs = []
    if results_csv.exists():
        lines = [line.strip() for line in results_csv.read_text(encoding="utf-8").splitlines() if line.strip()]
        if len(lines) > 1:
            headers = [h.strip() for h in lines[0].split(",")]
            for line in lines[1:]:
                vals = [v.strip() for v in line.split(",")]
                epoch_logs.append(dict(zip(headers, vals)))
    print(f"Logged {len(epoch_logs)} completed epochs from results.csv.")

    # Save summary report
    summary = {
        "status": "COMPLETED",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "hardware": env_info,
        "hyperparameters": {
            "architecture": "YOLO11n-P2",
            "epochs": 100,
            "batch_size": 1,
            "imgsz": 416,
            "optimizer": "AdamW",
            "lr0": 0.001,
            "lrf": 0.01,
            "cos_lr": True,
            "warmup_epochs": 3.0,
            "amp": True,
            "device": "cuda:0",
            "workers": 0
        },
        "execution": {
            "total_duration_seconds": round(total_duration_sec, 2),
            "total_duration_minutes": round(total_duration_sec / 60, 2),
            "peak_vram_allocated_mb": round(peak_vram_mb, 1),
            "peak_vram_reserved_mb": round(peak_vram_res_mb, 1),
            "epochs_completed": len(epoch_logs)
        },
        "checkpoints": {
            "best_checkpoint_path": str(target_best_weights),
            "best_checkpoint_size_mb": round(target_best_weights.stat().st_size / (1024 ** 2), 2),
            "best_checkpoint_sha256": best_sha256,
            "last_checkpoint_path": str(last_weights_src),
            "last_checkpoint_sha256": last_sha256
        },
        "validation_metrics_best": val_metrics,
        "first_epoch_log": epoch_logs[0] if epoch_logs else None,
        "final_epoch_log": epoch_logs[-1] if epoch_logs else None,
        "all_epoch_logs_count": len(epoch_logs)
    }

    out_summary_file = REPORTS_DIR / "phase20_full_gpu_training_summary.json"
    with open(out_summary_file, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print(f"\nArchived full GPU training summary to: {out_summary_file}")
    return summary

if __name__ == "__main__":
    run_full_100e_training()
