"""
MicroCount AI - Master Reinforcement & Fine-Tuning Execution Engine
Trains YOLO11 on the comprehensive universal dataset (real + class balanced + hard-negatives + reference standard).
Exports best checkpoint to models/microcount_universal_master.pt and creates ONNX runtime session.
"""

import os
import sys
from pathlib import Path
from ultralytics import YOLO

BASE_DIR = Path(r"d:\Microcount AI")
MODEL_DIR = BASE_DIR / "models"
YAML_PATH = BASE_DIR / "data" / "master_universal.yaml"
OUTPUT_WEIGHTS = MODEL_DIR / "microcount_universal_master.pt"

def main():
    print("=" * 60)
    print("MICROCOUNT AI - MASTER COMPREHENSIVE TRAINING PIPELINE")
    print("=" * 60)
    
    # Start from best existing real checkpoint
    init_checkpoint = MODEL_DIR / "microcount_yolo_exp_balanced.pt"
    if not init_checkpoint.exists():
        init_checkpoint = MODEL_DIR / "microcount_yolo_trained.pt"
    
    print(f"[INFO] Initializing YOLO from: {init_checkpoint.name}")
    model = YOLO(str(init_checkpoint))
    
    print(f"[INFO] Training on Master Universal Dataset ({YAML_PATH})...")
    # Fine-tuning parameters optimized for CPU execution
    results = model.train(
        data=str(YAML_PATH),
        epochs=15,
        imgsz=512,
        batch=8,
        device="cpu",
        workers=2,
        optimizer="AdamW",
        lr0=0.001,
        lrf=0.01,
        patience=10,
        save=True,
        project=str(MODEL_DIR / "runs"),
        name="master_universal_train",
        exist_ok=True,
        verbose=True
    )
    
    best_pt = MODEL_DIR / "runs" / "master_universal_train" / "weights" / "best.pt"
    if best_pt.exists():
        import shutil
        shutil.copy2(best_pt, OUTPUT_WEIGHTS)
        print(f"\n[SUCCESS] Master model saved to: {OUTPUT_WEIGHTS}")
        
        # Export ONNX for high-speed inference
        try:
            print("[INFO] Exporting to ONNX format...")
            best_model = YOLO(str(OUTPUT_WEIGHTS))
            best_model.export(format="onnx", imgsz=512)
            print("[SUCCESS] ONNX export complete.")
        except Exception as oe:
            print(f"[NOTE] ONNX export note: {oe}")
    else:
        print("[WARN] best.pt not found, saving last...")
        last_pt = MODEL_DIR / "runs" / "master_universal_train" / "weights" / "last.pt"
        if last_pt.exists():
            import shutil
            shutil.copy2(last_pt, OUTPUT_WEIGHTS)

if __name__ == "__main__":
    main()
