"""
MicroCount AI — First Genuine Real-Data YOLO11 Model Training & Validation Engine
Trains YOLO11n on genuine environmental/laboratory microplastic microscopy images.
Evaluates independently on unseen real test specimens (zero data leakage) and compares against synthetic model.
"""

import os
import shutil
import json
import time
from pathlib import Path
import numpy as np
from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"
REPORTS_DIR = DATA_DIR / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

DATA_YAML = DATA_DIR / "real_microplastics.yaml"
OUTPUT_PT = MODELS_DIR / "microcount_yolo_real_v1.pt"
OUTPUT_ONNX = MODELS_DIR / "microcount_yolo_real_v1.onnx"
SYNTHETIC_PT = MODELS_DIR / "microcount_yolo_trained.pt"
REPORT_FILE = REPORTS_DIR / "real_model_evaluation.json"

CLASSES = ["Fibre", "Fragment", "Film", "Pellet"]

def main(epochs=5, imgsz=416, batch=8):
    print("=" * 70)
    print(" MICROCOUNT AI: FIRST GENUINE REAL-DATA MODEL TRAINING & EVALUATION")
    print("=" * 70)
    print(f" Dataset Config:     {DATA_YAML}")
    print(f" Target Epochs:      {epochs}")
    print(f" Image Resolution:   {imgsz}x{imgsz}")
    print(f" Batch Size:         {batch}")
    print(f" Hardware Device:    CPU")
    print("=" * 70 + "\n")
    
    t_start = time.time()
    
    # 1. Load pretrained base model
    model = YOLO("yolo11n.pt")
    
    # 2. Train on real microscopy dataset
    train_results = model.train(
        data=str(DATA_YAML),
        epochs=epochs,
        imgsz=imgsz,
        batch=batch,
        device="cpu",
        workers=0,
        project=str(MODELS_DIR / "runs" / "detect"),
        name="microcount_real_v1",
        exist_ok=True,
        hsv_h=0.015,
        hsv_s=0.5,
        hsv_v=0.3,
        degrees=180.0,
        scale=0.2,
        fliplr=0.5,
        flipud=0.5,
        plots=False,
        save=True,
        verbose=True
    )
    
    t_train = time.time() - t_start
    print(f"\n[+] Real model training finished in {t_train:.1f} seconds.")
    
    # Locate best checkpoint
    best_weights = MODELS_DIR / "runs" / "detect" / "microcount_real_v1" / "weights" / "best.pt"
    if not best_weights.exists():
        best_weights = MODELS_DIR / "runs" / "detect" / "microcount_real_v1" / "weights" / "last.pt"
        
    shutil.copy2(best_weights, OUTPUT_PT)
    print(f"[+] Saved PyTorch checkpoint: {OUTPUT_PT} ({OUTPUT_PT.stat().st_size / 1e6:.2f} MB)")
    
    # Export to ONNX
    print("[*] Exporting real-trained model to ONNX...")
    trained_real = YOLO(str(OUTPUT_PT))
    onnx_path = trained_real.export(format="onnx", imgsz=imgsz, dynamic=False, opset=17)
    if Path(onnx_path).resolve() != OUTPUT_ONNX.resolve():
        shutil.copy2(onnx_path, OUTPUT_ONNX)
    print(f"[+] Saved ONNX checkpoint: {OUTPUT_ONNX} ({OUTPUT_ONNX.stat().st_size / 1e6:.2f} MB)")
    
    # 3. Independent Validation on Unseen Real Test Set
    print("\n" + "=" * 70)
    print(" INDEPENDENT EVALUATION ON UNSEEN REAL MICROSCOPY TEST SET")
    print("=" * 70)
    
    val_results = trained_real.val(
        data=str(DATA_YAML),
        split="test",
        imgsz=imgsz,
        batch=batch,
        device="cpu",
        workers=0,
        verbose=False
    )
    
    real_metrics = {
        "precision": float(val_results.results_dict.get("metrics/precision(B)", 0.0)),
        "recall": float(val_results.results_dict.get("metrics/recall(B)", 0.0)),
        "mAP50": float(val_results.results_dict.get("metrics/mAP50(B)", 0.0)),
        "mAP50_95": float(val_results.results_dict.get("metrics/mAP50-95(B)", 0.0)),
        "fitness": float(val_results.results_dict.get("fitness", 0.0))
    }
    p = real_metrics["precision"]
    r = real_metrics["recall"]
    f1 = (2 * p * r / (p + r)) if (p + r) > 0 else 0.0
    real_metrics["f1_score"] = round(f1, 4)
    
    print(f"Real Model Test Metrics:")
    print(f" - Precision: {real_metrics['precision']:.4f}")
    print(f" - Recall:    {real_metrics['recall']:.4f}")
    print(f" - F1-Score:  {real_metrics['f1_score']:.4f}")
    print(f" - mAP@50:    {real_metrics['mAP50']:.4f}")
    print(f" - mAP@50-95: {real_metrics['mAP50_95']:.4f}")
    
    # 4. Compare with Synthetic-Trained Model on Unseen Real Test Set
    print("\n" + "=" * 70)
    print(" EVALUATION OF SYNTHETIC-TRAINED MODEL ON IDENTICAL REAL TEST SET")
    print("=" * 70)
    
    synth_model = YOLO(str(SYNTHETIC_PT))
    synth_val = synth_model.val(
        data=str(DATA_YAML),
        split="test",
        imgsz=imgsz,
        batch=batch,
        device="cpu",
        workers=0,
        verbose=False
    )
    
    synth_metrics = {
        "precision": float(synth_val.results_dict.get("metrics/precision(B)", 0.0)),
        "recall": float(synth_val.results_dict.get("metrics/recall(B)", 0.0)),
        "mAP50": float(synth_val.results_dict.get("metrics/mAP50(B)", 0.0)),
        "mAP50_95": float(synth_val.results_dict.get("metrics/mAP50-95(B)", 0.0)),
        "fitness": float(synth_val.results_dict.get("fitness", 0.0))
    }
    sp = synth_metrics["precision"]
    sr = synth_metrics["recall"]
    sf1 = (2 * sp * sr / (sp + sr)) if (sp + sr) > 0 else 0.0
    synth_metrics["f1_score"] = round(sf1, 4)
    
    print(f"Synthetic Model on Real Test Set:")
    print(f" - Precision: {synth_metrics['precision']:.4f}")
    print(f" - Recall:    {synth_metrics['recall']:.4f}")
    print(f" - F1-Score:  {synth_metrics['f1_score']:.4f}")
    print(f" - mAP@50:    {synth_metrics['mAP50']:.4f}")
    print(f" - mAP@50-95: {synth_metrics['mAP50_95']:.4f}")
    
    # Save comparison report
    full_report = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "dataset_name": "MicroCount AI Real Microscopy Dataset (Cornell PEESE Group)",
        "train_images": 56,
        "val_images": 14,
        "test_images": 14,
        "total_images": 84,
        "total_annotations": 2542,
        "training_config": {
            "model_architecture": "YOLO11n",
            "epochs": epochs,
            "imgsz": imgsz,
            "batch_size": batch,
            "optimizer": "auto",
            "training_duration_s": round(t_train, 1)
        },
        "real_model_weights": {
            "pytorch": str(OUTPUT_PT.name),
            "pytorch_size_mb": round(OUTPUT_PT.stat().st_size / 1e6, 2),
            "onnx": str(OUTPUT_ONNX.name),
            "onnx_size_mb": round(OUTPUT_ONNX.stat().st_size / 1e6, 2)
        },
        "test_evaluation_comparison": {
            "real_trained_model": real_metrics,
            "synthetic_trained_model": synth_metrics,
            "delta_mAP50": round(real_metrics["mAP50"] - synth_metrics["mAP50"], 4),
            "delta_recall": round(real_metrics["recall"] - synth_metrics["recall"], 4)
        }
    }
    
    with open(REPORT_FILE, "w", encoding="utf-8") as rf:
        json.dump(full_report, rf, indent=2)
        
    print(f"\n[+] Full evaluation comparison report saved to: {REPORT_FILE}")
    print("=" * 70)

if __name__ == "__main__":
    main()
