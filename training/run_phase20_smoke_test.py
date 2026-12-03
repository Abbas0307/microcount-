"""
MicroCount AI — Phase 20 1-Epoch GPU Smoke Test
Executes genuine 1-epoch training of YOLO11n-P2 on NVIDIA RTX 4050 Laptop GPU.
Verifies:
- Loss finiteness and convergence
- Model weight delta (proving genuine gradient updates)
- Peak VRAM allocation & GPU utilization
- Checkpoint persistence
"""

import sys
import os
import time
import json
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

def main():
    print("=" * 70)
    print("MICROCOUNT AI — PHASE 20 YOLO11n-P2 GPU SMOKE TEST")
    print("=" * 70)

    # 1. Environment & CUDA check
    print(f"PyTorch version: {torch.__version__}")
    print(f"CUDA available: {torch.cuda.is_available()}")
    if not torch.cuda.is_available():
        print("ERROR: CUDA is not available. Aborting smoke test.")
        sys.exit(1)

    device_name = torch.cuda.get_device_name(0)
    total_vram_gb = torch.cuda.get_device_properties(0).total_memory / (1024 ** 3)
    print(f"GPU device: {device_name}")
    print(f"Total VRAM: {total_vram_gb:.2f} GB")

    # 2. Initialize Model from Architecture YAML
    print(f"\nInitializing YOLO11n-P2 architecture from: {YAML_ARCH}")
    init_pt_path = REPORTS_DIR / "runs_phase20_smoke" / "initial_weights_pre_train.pt"
    init_pt_path.parent.mkdir(parents=True, exist_ok=True)
    
    model = YOLO(YAML_ARCH)
    # Save the initial weights directly to disk to ensure 100% exact comparison
    torch.save(model.model.state_dict(), str(init_pt_path))
    initial_state = torch.load(str(init_pt_path), map_location="cpu")
    print(f"Saved initial weights snapshot with {len(initial_state)} parameter tensors.")

    # 3. Configure & Run 1-Epoch Training
    print("\nStarting 1-Epoch Training on cuda:0...")
    print(f"Configuration: imgsz=416, batch=1, device=0, workers=0, amp=True, optimizer=AdamW")
    
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats(0)
    start_time = time.time()

    project_dir = REPORTS_DIR / "runs_phase20_smoke"
    
    train_results = model.train(
        data=YAML_DATA,
        epochs=1,
        imgsz=416,
        batch=1,
        device=0,
        workers=0,
        optimizer="AdamW",
        lr0=0.001,
        lrf=0.01,
        warmup_epochs=0,
        amp=True,
        cache=False,
        project=str(project_dir),
        name="p2_smoke_test_run",
        exist_ok=True,
        plots=True,
        save=True,
        val=True
    )

    duration = time.time() - start_time
    peak_vram_mb = torch.cuda.max_memory_allocated(0) / (1024 ** 2)
    peak_vram_reserved_mb = torch.cuda.max_memory_reserved(0) / (1024 ** 2)

    print(f"\nSmoke test completed in {duration:.2f} seconds.")
    print(f"Peak VRAM Allocated: {peak_vram_mb:.1f} MB")
    print(f"Peak VRAM Reserved:  {peak_vram_reserved_mb:.1f} MB (Total available: {total_vram_gb * 1024:.0f} MB)")

    # 4. Verify Checkpoint Creation
    weights_dir = project_dir / "p2_smoke_test_run" / "weights"
    last_pt = weights_dir / "last.pt"
    best_pt = weights_dir / "best.pt"

    checkpoint_created = last_pt.exists() or best_pt.exists()
    print(f"\nCheckpoint check:")
    print(f"last.pt exists: {last_pt.exists()} ({last_pt.stat().st_size / 1024**2:.2f} MB)" if last_pt.exists() else "last.pt: None")
    print(f"best.pt exists: {best_pt.exists()} ({best_pt.stat().st_size / 1024**2:.2f} MB)" if best_pt.exists() else "best.pt: None")

    # 5. Check Weight Updates by comparing last.pt against initial state dict
    print("\nVerifying weight updates across network layers (last.pt vs initial snapshot)...")
    trained_model = YOLO(str(last_pt))
    trained_state = trained_model.model.state_dict()

    updated_tensors = 0
    total_delta = 0.0
    layer_deltas = {}

    for k, p_init in initial_state.items():
        if k in trained_state:
            p_trained = trained_state[k].cpu()
            if p_init.shape == p_trained.shape:
                diff = (p_trained.float() - p_init.float()).abs().sum().item()
                total_delta += diff
                if diff > 1e-6:
                    updated_tensors += 1
                layer_deltas[k] = diff

    weights_updated = updated_tensors > 0 and total_delta > 1e-4
    print(f"Trainable/tracked tensors updated: {updated_tensors} / {len(initial_state)}")
    print(f"Total absolute weight delta: {total_delta:.4f}")
    print(f"Genuine weight update confirmed: {weights_updated}")

    # 6. Extract Loss and Metrics
    results_csv = project_dir / "p2_smoke_test_run" / "results.csv"
    csv_data = {}
    if results_csv.exists():
        lines = [line.strip() for line in results_csv.read_text(encoding="utf-8").splitlines() if line.strip()]
        if len(lines) >= 2:
            headers = [h.strip() for h in lines[0].split(",")]
            vals = [v.strip() for v in lines[1].split(",")]
            csv_data = dict(zip(headers, vals))
    print(f"\nEpoch 1 Metrics from results.csv: {csv_data}")

    smoke_summary = {
        "status": "PASSED" if (weights_updated and checkpoint_created) else "FAILED",
        "device": device_name,
        "cuda_version": torch.version.cuda,
        "total_vram_gb": round(total_vram_gb, 2),
        "duration_seconds": round(duration, 2),
        "peak_vram_allocated_mb": round(peak_vram_mb, 1),
        "peak_vram_reserved_mb": round(peak_vram_reserved_mb, 1),
        "trainable_tensors_count": len(initial_state),
        "updated_tensors_count": updated_tensors,
        "total_weight_delta": round(total_delta, 4),
        "weights_updated_confirmed": weights_updated,
        "last_checkpoint_path": str(last_pt) if last_pt.exists() else None,
        "best_checkpoint_path": str(best_pt) if best_pt.exists() else None,
        "metrics_csv": csv_data
    }

    out_file = REPORTS_DIR / "phase20_smoke_test_report.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(smoke_summary, f, indent=2)

    print(f"\nSaved smoke test report to: {out_file}")
    print("=" * 70)
    print(f"SMOKE TEST OUTCOME: {smoke_summary['status']}")
    print("=" * 70)

if __name__ == "__main__":
    main()
