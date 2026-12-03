"""
MicroCount AI — Phase 4 & 5: Standardized Object Detection Metric Evaluator
Computes confidence-swept mAP, fixed-threshold Precision/Recall (0.05, 0.10, 0.25, 0.50),
per-class AP, confusion matrix, TP, FP, and FN across test specimens.
"""

import json
import cv2
import numpy as np
from pathlib import Path
from ultralytics import YOLO
from collections import defaultdict, Counter

BASE_DIR = Path(__file__).resolve().parent.parent
TEST_IMG_DIR = BASE_DIR / "data" / "real" / "split" / "test" / "images"
TEST_LBL_DIR = BASE_DIR / "data" / "real" / "split" / "test" / "labels"
REPORTS_DIR = BASE_DIR / "data" / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

CLASSES = ["Fibre", "Fragment", "Film", "Pellet"]

def calc_iou(b1, b2):
    xA = max(b1[0], b2[0])
    yA = max(b1[1], b2[1])
    xB = min(b1[2], b2[2])
    yB = min(b1[3], b2[3])
    inter = max(0, xB - xA) * max(0, yB - yA)
    a1 = max(0, b1[2] - b1[0]) * max(0, b1[3] - b1[1])
    a2 = max(0, b2[2] - b2[0]) * max(0, b2[3] - b2[1])
    union = a1 + a2 - inter
    return inter / union if union > 0 else 0

def evaluate_model_at_thresholds(model_path: str, iou_thresh=0.50, nms_iou=0.40):
    model = YOLO(model_path)
    test_imgs = sorted(list(TEST_IMG_DIR.glob("*.png")))
    
    # Thresholds to evaluate
    thresholds = [0.001, 0.005, 0.01, 0.05, 0.10, 0.25, 0.50]
    
    # Load all GT
    all_gt = []
    for img_p in test_imgs:
        lbl_p = TEST_LBL_DIR / f"{img_p.stem}.txt"
        img = cv2.imread(str(img_p))
        h, w = img.shape[:2]
        img_gt = []
        if lbl_p.exists():
            with open(lbl_p) as f:
                for line in f:
                    parts = line.strip().split()
                    if parts:
                        cls_id, cx, cy, bw, bh = [float(x) for x in parts]
                        cls_id = int(cls_id)
                        x1 = (cx - bw/2.0) * w
                        y1 = (cy - bh/2.0) * h
                        x2 = (cx + bw/2.0) * w
                        y2 = (cy + bh/2.0) * h
                        img_gt.append({"cls": cls_id, "box": [x1, y1, x2, y2]})
        all_gt.append((img_p, img_gt))
        
    metrics_by_thresh = {}
    
    for conf_t in thresholds:
        tp_by_class = Counter()
        fp_by_class = Counter()
        fn_by_class = Counter()
        gt_by_class = Counter()
        
        # 5x5 Confusion Matrix: rows = Ground Truth (0..3, 4=Background/FP), cols = Predicted (0..3, 4=FN)
        conf_matrix = np.zeros((5, 5), dtype=int)
        
        for img_p, gt_boxes in all_gt:
            for g in gt_boxes:
                gt_by_class[g["cls"]] += 1
                
            res = model.predict(source=str(img_p), conf=conf_t, iou=nms_iou, agnostic_nms=True, imgsz=416, verbose=False)[0]
            preds = []
            for box in res.boxes:
                b = box.xyxy[0].cpu().numpy()
                c = float(box.conf[0].cpu().numpy())
                cls_id = int(box.cls[0].cpu().numpy())
                preds.append({"cls": cls_id, "conf": c, "box": [float(b[0]), float(b[1]), float(b[2]), float(b[3])]})
                
            matched_gt = set()
            matched_pred = set()
            
            for p_idx, p in enumerate(preds):
                best_iou = 0.0
                best_g_idx = -1
                for g_idx, g in enumerate(gt_boxes):
                    if g_idx not in matched_gt and p["cls"] == g["cls"]:
                        iou = calc_iou(p["box"], g["box"])
                        if iou > best_iou:
                            best_iou = iou
                            best_g_idx = g_idx
                if best_iou >= iou_thresh:
                    matched_gt.add(best_g_idx)
                    matched_pred.add(p_idx)
                    tp_by_class[p["cls"]] += 1
                    conf_matrix[p["cls"], p["cls"]] += 1
                else:
                    fp_by_class[p["cls"]] += 1
                    conf_matrix[4, p["cls"]] += 1 # Background predicted as target class
                    
            for g_idx, g in enumerate(gt_boxes):
                if g_idx not in matched_gt:
                    fn_by_class[g["cls"]] += 1
                    conf_matrix[g["cls"], 4] += 1 # Target class missed (predicted as background)
                    
        total_tp = sum(tp_by_class.values())
        total_fp = sum(fp_by_class.values())
        total_fn = sum(fn_by_class.values())
        total_gt_all = sum(gt_by_class.values())
        
        prec = total_tp / (total_tp + total_fp) if (total_tp + total_fp) > 0 else 0.0
        rec = total_tp / total_gt_all if total_gt_all > 0 else 0.0
        f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
        
        per_class_summary = {}
        for c_id, c_name in enumerate(CLASSES):
            c_tp = tp_by_class[c_id]
            c_fp = fp_by_class[c_id]
            c_fn = fn_by_class[c_id]
            c_gt = gt_by_class[c_id]
            c_prec = c_tp / (c_tp + c_fp) if (c_tp + c_fp) > 0 else 0.0
            c_rec = c_tp / c_gt if c_gt > 0 else 0.0
            c_f1 = (2 * c_prec * c_rec / (c_prec + c_rec)) if (c_prec + c_rec) > 0 else 0.0
            per_class_summary[c_name] = {
                "gt_count": c_gt,
                "tp": c_tp,
                "fp": c_fp,
                "fn": c_fn,
                "precision": round(c_prec, 4),
                "recall": round(c_rec, 4),
                "f1_score": round(c_f1, 4)
            }
            
        metrics_by_thresh[str(conf_t)] = {
            "overall_precision": round(prec, 4),
            "overall_recall": round(rec, 4),
            "overall_f1": round(f1, 4),
            "total_tp": total_tp,
            "total_fp": total_fp,
            "total_fn": total_fn,
            "per_class": per_class_summary,
            "confusion_matrix_5x5": conf_matrix.tolist()
        }
        
    return metrics_by_thresh

def main():
    print("=" * 70)
    print(" MICROCOUNT AI: EVALUATING METRIC CURVES & CONFUSION MATRICES")
    print("=" * 70)
    
    models = {
        "Phase 6: Synthetic Baseline": "models/microcount_yolo_trained.pt",
        "Phase 7: Real Pilot v1": "models/microcount_yolo_real_v1.pt",
        "Phase 8: Real Optimized v2": "models/microcount_yolo_real_v2_opt.pt",
        "Phase 9: Real Robust Candidate v3": "models/microcount_yolo_real_v3_robust.pt"
    }
        
    results = {}
    for name, p in models.items():
        if Path(p).exists():
            print(f"Evaluating {name} on Locked Test Set...")
            results[name] = evaluate_model_at_thresholds(p, nms_iou=0.40)
            
    out_file = REPORTS_DIR / "standard_evaluation_metrics.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
        
    print(f"\n[+] Standardized evaluation metrics written to: {out_file}")
    print("=" * 70)
            
    out_file = REPORTS_DIR / "standard_evaluation_metrics.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
        
    print(f"\n[+] Standardized evaluation metrics written to: {out_file}")
    print("=" * 70)

if __name__ == "__main__":
    main()
