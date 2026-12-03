"""
MicroCount AI — Phase 20 Training Dynamics & Checkpoint Auditor
Analyzes results.csv, identifies best epoch, inspects validation loss explosion / overfitting,
reproduces validation metrics from best.pt, and compares with reference checkpoints.
"""

import csv
import json
from pathlib import Path
from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = BASE_DIR / "data" / "reports"
CSV_PATH = REPORTS_DIR / "runs_phase20_p2" / "p2_full_train_100e" / "results.csv"
BEST_PT = BASE_DIR / "models" / "microcount_yolo11n_p2_gpu_trained.pt"
LAST_PT = REPORTS_DIR / "runs_phase20_p2" / "p2_full_train_100e" / "weights" / "last.pt"
YAML_DATA = str((BASE_DIR / "data" / "real_with_hard_negatives_local.yaml").resolve()).replace("\\", "/")

def analyze():
    with open(CSV_PATH, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        raw_rows = list(reader)

    rows = [{k.strip(): v.strip() for k, v in r.items()} for r in raw_rows]
    print(f"Total epoch records in results.csv: {len(rows)}")

    best_epoch_fit = -1
    best_fitness = -1.0
    best_epoch_map50 = -1
    best_map50 = -1.0

    trajectory = []

    for r in rows:
        ep = int(r["epoch"])
        p = float(r["metrics/precision(B)"])
        rec = float(r["metrics/recall(B)"])
        map50 = float(r["metrics/mAP50(B)"])
        map95 = float(r["metrics/mAP50-95(B)"])
        train_box = float(r["train/box_loss"])
        train_cls = float(r["train/cls_loss"])
        train_dfl = float(r["train/dfl_loss"])
        val_box = float(r["val/box_loss"])
        val_cls = float(r["val/cls_loss"])
        val_dfl = float(r["val/dfl_loss"])
        lr = float(r["lr/pg0"])

        # Ultralytics default fitness definition
        fit = 0.1 * map50 + 0.9 * map95

        if fit > best_fitness:
            best_fitness = fit
            best_epoch_fit = ep
        if map50 > best_map50:
            best_map50 = map50
            best_epoch_map50 = ep

        trajectory.append({
            "epoch": ep,
            "train_box": train_box,
            "train_cls": train_cls,
            "train_dfl": train_dfl,
            "val_box": val_box,
            "val_cls": val_cls,
            "val_dfl": val_dfl,
            "precision": p,
            "recall": rec,
            "map50": map50,
            "map50_95": map95,
            "fitness": fit,
            "lr": lr
        })

    print(f"\nBest Epoch by Ultralytics Fitness (0.1*mAP50 + 0.9*mAP50-95): Epoch {best_epoch_fit}")
    best_fit_row = trajectory[best_epoch_fit - 1]
    print(f"  Precision: {best_fit_row['precision'] * 100:.2f}%")
    print(f"  Recall:    {best_fit_row['recall'] * 100:.2f}%")
    print(f"  mAP@50:    {best_fit_row['map50'] * 100:.2f}%")
    print(f"  mAP@50-95: {best_fit_row['map50_95'] * 100:.2f}%")
    print(f"  Train Losses: box={best_fit_row['train_box']:.3f}, cls={best_fit_row['train_cls']:.3f}, dfl={best_fit_row['train_dfl']:.3f}")
    print(f"  Val Losses:   box={best_fit_row['val_box']:.3f}, cls={best_fit_row['val_cls']:.3f}, dfl={best_fit_row['val_dfl']:.3f}")

    print(f"\nBest Epoch by mAP@50: Epoch {best_epoch_map50}")
    best_map_row = trajectory[best_epoch_map50 - 1]
    print(f"  Precision: {best_map_row['precision'] * 100:.2f}%")
    print(f"  Recall:    {best_map_row['recall'] * 100:.2f}%")
    print(f"  mAP@50:    {best_map_row['map50'] * 100:.2f}%")
    print(f"  mAP@50-95: {best_map_row['map50_95'] * 100:.2f}%")
    print(f"  Train Losses: box={best_map_row['train_box']:.3f}, cls={best_map_row['train_cls']:.3f}, dfl={best_map_row['train_dfl']:.3f}")
    print(f"  Val Losses:   box={best_map_row['val_box']:.3f}, cls={best_map_row['val_cls']:.3f}, dfl={best_map_row['val_dfl']:.3f}")

    # Inspect Overfitting / Stability
    # Find epoch when val_cls_loss starts diverging
    min_val_cls_epoch = min(trajectory, key=lambda x: x["val_cls"])
    max_val_cls_epoch = max(trajectory, key=lambda x: x["val_cls"])
    print(f"\nValidation Loss Dynamics:")
    print(f"  Minimum Val Classification Loss: {min_val_cls_epoch['val_cls']:.3f} at Epoch {min_val_cls_epoch['epoch']}")
    print(f"  Maximum Val Classification Loss: {max_val_cls_epoch['val_cls']:.3f} at Epoch {max_val_cls_epoch['epoch']}")
    print(f"  Epoch 100 Val Cls Loss: {trajectory[-1]['val_cls']:.3f}")

    # Checkpoint Validation Reproduction
    print("\nValidating best.pt on canonical validation split...")
    best_model = YOLO(str(BEST_PT))
    val_best = best_model.val(data=YAML_DATA, imgsz=416, batch=1, device=0, split="val", verbose=False)
    
    print("\nValidating last.pt on canonical validation split...")
    last_model = YOLO(str(LAST_PT))
    val_last = last_model.val(data=YAML_DATA, imgsz=416, batch=1, device=0, split="val", verbose=False)

    detailed_report = {
        "total_epochs": len(rows),
        "best_epoch_fitness": best_epoch_fit,
        "best_epoch_fitness_metrics": best_fit_row,
        "best_epoch_map50": best_epoch_map50,
        "best_epoch_map50_metrics": best_map_row,
        "min_val_cls_epoch": min_val_cls_epoch,
        "max_val_cls_epoch": max_val_cls_epoch,
        "final_epoch_metrics": trajectory[-1],
        "reproduced_best_val": {
            "precision": round(float(val_best.box.mp) * 100, 2),
            "recall": round(float(val_best.box.mr) * 100, 2),
            "map50": round(float(val_best.box.map50) * 100, 2),
            "map50_95": round(float(val_best.box.map) * 100, 2)
        },
        "reproduced_last_val": {
            "precision": round(float(val_last.box.mp) * 100, 2),
            "recall": round(float(val_last.box.mr) * 100, 2),
            "map50": round(float(val_last.box.map50) * 100, 2),
            "map50_95": round(float(val_last.box.map) * 100, 2)
        },
        "milestones": [
            trajectory[0],    # Epoch 1
            trajectory[9],    # Epoch 10
            trajectory[19],   # Epoch 20
            trajectory[29],   # Epoch 30
            trajectory[39],   # Epoch 40
            trajectory[49],   # Epoch 50
            trajectory[59],   # Epoch 60
            trajectory[69],   # Epoch 70
            trajectory[79],   # Epoch 80
            trajectory[89],   # Epoch 90
            trajectory[99]    # Epoch 100
        ]
    }

    out_json = REPORTS_DIR / "phase20_training_analysis.json"
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(detailed_report, f, indent=2)

    print(f"\nSaved detailed analysis to: {out_json}")

if __name__ == "__main__":
    analyze()
