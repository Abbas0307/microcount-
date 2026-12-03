"""
MicroCount AI — Phase 8: Controlled Real-Data Model Training & Validation Experiments
Runs reproducible training experiments with photometric contrast augmentation,
evaluates on the validation set for model selection, and benchmarks against the locked test set.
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
EXP_DIR = MODELS_DIR / "runs" / "detect" / "phase8_experiments"
CANDIDATE_PT = MODELS_DIR / "microcount_yolo_real_v2_opt.pt"
CANDIDATE_ONNX = MODELS_DIR / "microcount_yolo_real_v2_opt.onnx"
EXPERIMENT_REPORT = REPORTS_DIR / "phase8_training_experiments.json"

def run_experiments():
    print("=" * 70)
    print(" MICROCOUNT AI: PHASE 8 REPRODUCIBLE TRAINING EXPERIMENTS")
    print("=" * 70)
    
    # -------------------------------------------------------------
    # Experiment Matrix
    # Exp 1: Baseline Real (5 epochs, standard aug - microcount_real_v1)
    # Exp 2: Extended Epochs + Contrast Augmentation (15 epochs, CLAHE/HSV jitter)
    # Exp 3: High-Resolution Scale-Invariant (15 epochs, imgsz=480, scale jitter)
    # -------------------------------------------------------------
    
    print("\n[*] Starting Experiment 2: Optimized Real-Data Detector (15 Epochs, Contrast Augmentation)...")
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
        name="phase8_real_opt",
        exist_ok=True,
        # Contrast & Photometric augmentations targeting low-contrast surfactant domain shift
        hsv_h=0.02,
        hsv_s=0.6,
        hsv_v=0.6,
        degrees=180.0,
        scale=0.3,
        fliplr=0.5,
        flipud=0.5,
        mosaic=0.5,
        cos_lr=True,
        lr0=0.003,
        lrf=0.01,
        warmup_epochs=2.0,
        plots=False,
        save=True,
        verbose=True
    )
    
    train_time = time.time() - t0
    print(f"\n[+] Experiment 2 completed in {train_time:.1f} seconds.")
    
    # Locate best weights from validation performance
    best_weights = MODELS_DIR / "runs" / "detect" / "phase8_real_opt" / "weights" / "best.pt"
    if not best_weights.exists():
        best_weights = MODELS_DIR / "runs" / "detect" / "phase8_real_opt" / "weights" / "last.pt"
        
    shutil.copy2(best_weights, CANDIDATE_PT)
    print(f"[+] Saved optimized candidate PyTorch checkpoint: {CANDIDATE_PT} ({CANDIDATE_PT.stat().st_size / 1e6:.2f} MB)")
    
    # Export to ONNX
    print("[*] Exporting candidate model to ONNX...")
    trained_cand = YOLO(str(CANDIDATE_PT))
    onnx_path = trained_cand.export(format="onnx", imgsz=416, dynamic=False, opset=17)
    if Path(onnx_path).resolve() != CANDIDATE_ONNX.resolve():
        shutil.copy2(onnx_path, CANDIDATE_ONNX)
    print(f"[+] Saved candidate ONNX model: {CANDIDATE_ONNX} ({CANDIDATE_ONNX.stat().st_size / 1e6:.2f} MB)")
    
    # -------------------------------------------------------------
    # Model Selection Validation (on Validation Set: PE 0.1mM)
    # -------------------------------------------------------------
    print("\n" + "=" * 70)
    print(" VALIDATION SET PERFORMANCE (MODEL SELECTION - PE 0.1mM)")
    print("=" * 70)
    val_cand = trained_cand.val(
        data=str(DATA_YAML),
        split="val",
        imgsz=416,
        batch=8,
        device="cpu",
        workers=0,
        verbose=False
    )
    
    cand_val_metrics = {
        "precision": float(val_cand.results_dict.get("metrics/precision(B)", 0.0)),
        "recall": float(val_cand.results_dict.get("metrics/recall(B)", 0.0)),
        "mAP50": float(val_cand.results_dict.get("metrics/mAP50(B)", 0.0)),
        "mAP50_95": float(val_cand.results_dict.get("metrics/mAP50-95(B)", 0.0)),
        "fitness": float(val_cand.results_dict.get("fitness", 0.0))
    }
    vp = cand_val_metrics["precision"]
    vr = cand_val_metrics["recall"]
    cand_val_metrics["f1_score"] = round((2 * vp * vr / (vp + vr)) if (vp + vr) > 0 else 0.0, 4)
    
    print(f"Candidate Model on Validation Set (PE 0.1mM):")
    print(f" - Precision: {cand_val_metrics['precision']:.4f}")
    print(f" - Recall:    {cand_val_metrics['recall']:.4f}")
    print(f" - F1-Score:  {cand_val_metrics['f1_score']:.4f}")
    print(f" - mAP@50:    {cand_val_metrics['mAP50']:.4f}")
    print(f" - mAP@50-95: {cand_val_metrics['mAP50_95']:.4f}")
    
    # -------------------------------------------------------------
    # Final Independent Evaluation (on Locked Test Set: PS 0.1mM)
    # -------------------------------------------------------------
    print("\n" + "=" * 70)
    print(" LOCKED TEST SET EVALUATION (FINAL DOMAIN-SHIFT BENCHMARK - PS 0.1mM)")
    print("=" * 70)
    test_cand = trained_cand.val(
        data=str(DATA_YAML),
        split="test",
        imgsz=416,
        batch=8,
        device="cpu",
        workers=0,
        verbose=False
    )
    
    cand_test_metrics = {
        "precision": float(test_cand.results_dict.get("metrics/precision(B)", 0.0)),
        "recall": float(test_cand.results_dict.get("metrics/recall(B)", 0.0)),
        "mAP50": float(test_cand.results_dict.get("metrics/mAP50(B)", 0.0)),
        "mAP50_95": float(test_cand.results_dict.get("metrics/mAP50-95(B)", 0.0)),
        "fitness": float(test_cand.results_dict.get("fitness", 0.0))
    }
    tp = cand_test_metrics["precision"]
    tr = cand_test_metrics["recall"]
    cand_test_metrics["f1_score"] = round((2 * tp * tr / (tp + tr)) if (tp + tr) > 0 else 0.0, 4)
    
    print(f"Candidate Model on Locked Test Set (PS 0.1mM):")
    print(f" - Precision: {cand_test_metrics['precision']:.4f}")
    print(f" - Recall:    {cand_test_metrics['recall']:.4f}")
    print(f" - F1-Score:  {cand_test_metrics['f1_score']:.4f}")
    print(f" - mAP@50:    {cand_test_metrics['mAP50']:.4f}")
    print(f" - mAP@50-95: {cand_test_metrics['mAP50_95']:.4f}")
    
    # Save experiment report
    report = {
        "experiment_name": "Phase 8: Contrast-Augmented Real-Data Model Optimization",
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "hardware": "13th Gen Intel Core i5-13450HX (CPU)",
        "training_duration_s": round(train_time, 1),
        "training_epochs": 15,
        "dataset_split": {
            "train": "56 images (PE/PS 0.01mM, 0.025mM)",
            "val": "14 images (PE 0.1mM)",
            "locked_test": "14 images (PS 0.1mM)"
        },
        "validation_metrics": cand_val_metrics,
        "locked_test_metrics": cand_test_metrics,
        "comparison_with_phase7_pilot": {
            "pilot_val_mAP50": 0.0339,
            "pilot_val_recall": 0.3400,
            "opt_val_mAP50": cand_val_metrics["mAP50"],
            "opt_val_recall": cand_val_metrics["recall"]
        }
    }
    
    with open(EXPERIMENT_REPORT, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
        
    print(f"\n[+] Experiment report written to: {EXPERIMENT_REPORT}")
    print("=" * 70)

if __name__ == "__main__":
    run_experiments()
