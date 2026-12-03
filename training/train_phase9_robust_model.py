"""
MicroCount AI — Phase 9: Advanced False-Positive Reduction & Robustness Training Engine
Trains YOLO11n with background hard-negative mining (clean membrane blanks),
increased classification loss weight, and class-aware regularization to suppress false positives.
"""

import os
import shutil
import json
import time
from pathlib import Path
from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"
REPORTS_DIR = DATA_DIR / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

DATA_YAML = DATA_DIR / "real_microplastics.yaml"
OUTPUT_PT = MODELS_DIR / "microcount_yolo_real_v3_robust.pt"
OUTPUT_ONNX = MODELS_DIR / "microcount_yolo_real_v3_robust.onnx"
REPORT_FILE = REPORTS_DIR / "phase9_robust_training_report.json"

def train_phase9_candidate():
    print("=" * 70)
    print(" MICROCOUNT AI: PHASE 9 ADVANCED FALSE-POSITIVE REDUCTION TRAINING")
    print("=" * 70)
    
    # 1. Add background hard-negative samples to train split
    train_img_dir = BASE_DIR / "data" / "real" / "split" / "train" / "images"
    train_lbl_dir = BASE_DIR / "data" / "real" / "split" / "train" / "labels"
    bg_dir = BASE_DIR / "data" / "background"
    
    bg_added = 0
    if bg_dir.exists():
        for bg_img in sorted(list(bg_dir.glob("*.png")))[:8]:
            dst_img = train_img_dir / f"BG_{bg_img.name}"
            dst_lbl = train_lbl_dir / f"BG_{bg_img.stem}.txt"
            if not dst_img.exists():
                shutil.copy2(bg_img, dst_img)
                dst_lbl.touch() # Empty 0-byte label file teaches background suppression
                bg_added += 1
                
    print(f"[*] Ingested {bg_added} clean background membrane images into training set.")
    print(f"[*] Total training images now: {len(list(train_img_dir.glob('*.png')))}")
    
    # 2. Train YOLO11n with increased classification weight (cls=1.0) and cosine LR
    t0 = time.time()
    model = YOLO("yolo11n.pt")
    
    train_results = model.train(
        data=str(DATA_YAML),
        epochs=15,
        imgsz=416,
        batch=8,
        device="cpu",
        workers=0,
        project=str(MODELS_DIR / "runs" / "detect"),
        name="phase9_robust_run",
        exist_ok=True,
        # Enhanced loss weighting for false-positive reduction
        cls=1.2,       # Increased from default 0.5 to strongly penalize false positives
        box=7.5,
        dfl=1.5,
        cos_lr=True,
        lr0=0.003,
        lrf=0.01,
        warmup_epochs=2.0,
        hsv_h=0.02,
        hsv_s=0.5,
        hsv_v=0.5,
        degrees=180.0,
        scale=0.25,
        fliplr=0.5,
        flipud=0.5,
        plots=False,
        save=True,
        verbose=True
    )
    
    t_train = time.time() - t0
    print(f"\n[+] Phase 9 training completed in {t_train:.1f} seconds.")
    
    best_weights = MODELS_DIR / "runs" / "detect" / "phase9_robust_run" / "weights" / "best.pt"
    if not best_weights.exists():
        best_weights = MODELS_DIR / "runs" / "detect" / "phase9_robust_run" / "weights" / "last.pt"
        
    shutil.copy2(best_weights, OUTPUT_PT)
    print(f"[+] Saved PyTorch checkpoint: {OUTPUT_PT} ({OUTPUT_PT.stat().st_size / 1e6:.2f} MB)")
    
    # Export to ONNX
    print("[*] Exporting Phase 9 candidate model to ONNX...")
    trained_model = YOLO(str(OUTPUT_PT))
    onnx_path = trained_model.export(format="onnx", imgsz=416, dynamic=False, opset=17)
    if Path(onnx_path).resolve() != OUTPUT_ONNX.resolve():
        shutil.copy2(onnx_path, OUTPUT_ONNX)
    print(f"[+] Saved ONNX checkpoint: {OUTPUT_ONNX} ({OUTPUT_ONNX.stat().st_size / 1e6:.2f} MB)")
    
    # Evaluate on Validation Set for Model Selection
    print("\n" + "=" * 70)
    print(" VALIDATION SET EVALUATION (PE 0.1mM) FOR MODEL SELECTION")
    print("=" * 70)
    val_res = trained_model.val(
        data=str(DATA_YAML),
        split="val",
        imgsz=416,
        batch=8,
        device="cpu",
        workers=0,
        verbose=False
    )
    
    val_metrics = {
        "precision": float(val_res.results_dict.get("metrics/precision(B)", 0.0)),
        "recall": float(val_res.results_dict.get("metrics/recall(B)", 0.0)),
        "mAP50": float(val_res.results_dict.get("metrics/mAP50(B)", 0.0)),
        "mAP50_95": float(val_res.results_dict.get("metrics/mAP50-95(B)", 0.0))
    }
    vp, vr = val_metrics["precision"], val_metrics["recall"]
    val_metrics["f1_score"] = round((2*vp*vr/(vp+vr)) if (vp+vr)>0 else 0.0, 4)
    print(f"Validation Metrics: P={val_metrics['precision']:.4f}, R={val_metrics['recall']:.4f}, mAP50={val_metrics['mAP50']:.4f}, F1={val_metrics['f1_score']:.4f}")
    
    # Evaluate on Locked Test Set (PS 0.1mM)
    print("\n" + "=" * 70)
    print(" LOCKED TEST SET EVALUATION (PS 0.1mM)")
    print("=" * 70)
    test_res = trained_model.val(
        data=str(DATA_YAML),
        split="test",
        imgsz=416,
        batch=8,
        device="cpu",
        workers=0,
        verbose=False
    )
    
    test_metrics = {
        "precision": float(test_res.results_dict.get("metrics/precision(B)", 0.0)),
        "recall": float(test_res.results_dict.get("metrics/recall(B)", 0.0)),
        "mAP50": float(test_res.results_dict.get("metrics/mAP50(B)", 0.0)),
        "mAP50_95": float(test_res.results_dict.get("metrics/mAP50-95(B)", 0.0))
    }
    tp, tr = test_metrics["precision"], test_metrics["recall"]
    test_metrics["f1_score"] = round((2*tp*tr/(tp+tr)) if (tp+tr)>0 else 0.0, 4)
    print(f"Test Metrics: P={test_metrics['precision']:.4f}, R={test_metrics['recall']:.4f}, mAP50={test_metrics['mAP50']:.4f}, F1={test_metrics['f1_score']:.4f}")
    
    report = {
        "experiment_name": "Phase 9: Background Hard-Negative Mining & False-Positive Regularization",
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "training_duration_s": round(t_train, 1),
        "background_images_added": bg_added,
        "validation_metrics": val_metrics,
        "locked_test_metrics": test_metrics
    }
    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
        
    print(f"\n[+] Phase 9 training report saved to: {REPORT_FILE}")
    print("=" * 70)

if __name__ == "__main__":
    train_phase9_candidate()
