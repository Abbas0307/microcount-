import os
import json
from pathlib import Path
from ultralytics import YOLO

MODELS = {
    "Candidate v3": "models/microcount_yolo_real_v3_robust.pt",
    "YOLO11n-P2 GPU": "models/microcount_yolo11n_p2_gpu_trained.pt",
    "Model B": "models/microcount_yolo_hard_negative.pt",
    "Synthetic Baseline v1": "models/microcount_yolo_trained.pt"
}

yaml_path = "data/real_with_hard_negatives_local.yaml"

print("=== CALCULATING OFFICIAL mAP@50 and mAP@50-95 ON VALIDATION SPLIT ===")
map_results = {}

for name, pt_path in MODELS.items():
    print(f"\nEvaluating mAP for {name} ({pt_path})...")
    try:
        model = YOLO(pt_path)
        metrics = model.val(
            data=yaml_path,
            split="val",
            imgsz=416,
            device="cpu",
            verbose=False,
            plots=False
        )
        map50 = float(metrics.box.map50)
        map50_95 = float(metrics.box.map)
        mp = float(metrics.box.mp)
        mr = float(metrics.box.mr)
        map_results[name] = {
            "mAP50": round(map50, 4),
            "mAP50_95": round(map50_95, 4),
            "mean_precision": round(mp, 4),
            "mean_recall": round(mr, 4)
        }
        print(f"  mAP@50: {map50:.4f} | mAP@50-95: {map50_95:.4f} | P: {mp:.4f} | R: {mr:.4f}")
    except Exception as e:
        print(f"  Failed: {e}")
        map_results[name] = {"error": str(e)}

out_file = Path("data/reports/phase31_map_metrics.json")
with open(out_file, "w", encoding="utf-8") as f:
    json.dump(map_results, f, indent=2)
print(f"\nSaved mAP metrics to {out_file}")
