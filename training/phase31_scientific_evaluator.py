import os
import sys
import json
import math
import time
from pathlib import Path
from collections import defaultdict, Counter
import cv2
import numpy as np
from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = BASE_DIR / "models"
DATA_DIR = BASE_DIR / "data"
VAL_IMG_DIR = DATA_DIR / "real_with_hard_negatives" / "val" / "images"
VAL_LBL_DIR = DATA_DIR / "real_with_hard_negatives" / "val" / "labels"

CLASSES = ["Fibre", "Fragment", "Film", "Pellet"]

CONFIGS = [
    {
        "id": "candidate_v3_conf05",
        "name": "Candidate v3 (Conf 0.05)",
        "model_path": str(MODELS_DIR / "microcount_yolo_real_v3_robust.pt"),
        "role": "Laboratory Reference Standard",
        "conf": 0.05,
        "iou": 0.40,
        "imgsz": 416
    },
    {
        "id": "p2_assisted_conf20",
        "name": "YOLO11n-P2 GPU Assisted (Conf 0.20)",
        "model_path": str(MODELS_DIR / "microcount_yolo11n_p2_gpu_trained.pt"),
        "role": "Experimental Research Candidate (Assisted)",
        "conf": 0.20,
        "iou": 0.40,
        "imgsz": 416
    },
    {
        "id": "p2_high_sensitivity_conf05",
        "name": "YOLO11n-P2 GPU High-Sensitivity (Conf 0.05)",
        "model_path": str(MODELS_DIR / "microcount_yolo11n_p2_gpu_trained.pt"),
        "role": "Experimental Research Candidate (High Sensitivity)",
        "conf": 0.05,
        "iou": 0.40,
        "imgsz": 416
    },
    {
        "id": "model_b_conf01",
        "name": "Model B (Conf 0.01)",
        "model_path": str(MODELS_DIR / "microcount_yolo_hard_negative.pt"),
        "role": "High-Recall Reference Standard",
        "conf": 0.01,
        "iou": 0.40,
        "imgsz": 416
    },
    {
        "id": "synthetic_baseline_conf25",
        "name": "Production Baseline v1 (Conf 0.25)",
        "model_path": str(MODELS_DIR / "microcount_yolo_trained.pt"),
        "role": "Production Baseline Active",
        "conf": 0.25,
        "iou": 0.40,
        "imgsz": 416
    }
]

def box_iou(b1, b2):
    xA = max(b1[0], b2[0])
    yA = max(b1[1], b2[1])
    xB = min(b1[2], b2[2])
    yB = min(b1[3], b2[3])
    inter_w = max(0.0, xB - xA)
    inter_h = max(0.0, yB - yA)
    inter_area = inter_w * inter_h
    
    a1 = max(0.0, b1[2] - b1[0]) * max(0.0, b1[3] - b1[1])
    a2 = max(0.0, b2[2] - b2[0]) * max(0.0, b2[3] - b2[1])
    union = a1 + a2 - inter_area
    return inter_area / union if union > 0 else 0.0

def load_val_dataset():
    images = sorted(list(VAL_IMG_DIR.glob("*.png")))
    dataset = []
    
    for img_p in images:
        img = cv2.imread(str(img_p))
        if img is None:
            continue
        h, w = img.shape[:2]
        lbl_p = VAL_LBL_DIR / f"{img_p.stem}.txt"
        
        boxes = []
        if lbl_p.exists():
            content = lbl_p.read_text(encoding="utf-8").strip()
            if content:
                for line in content.splitlines():
                    parts = line.split()
                    if len(parts) >= 5:
                        cls_id = int(parts[0])
                        cx, cy, bw, bh = map(float, parts[1:5])
                        x1 = max(0.0, (cx - bw / 2.0) * w)
                        y1 = max(0.0, (cy - bh / 2.0) * h)
                        x2 = min(float(w), (cx + bw / 2.0) * w)
                        y2 = min(float(h), (cy + bh / 2.0) * h)
                        area = (x2 - x1) * (y2 - y1)
                        
                        if area < 32**2:
                            tier = "small"
                        elif area <= 96**2:
                            tier = "medium"
                        else:
                            tier = "large"
                            
                        boxes.append({
                            "class": cls_id,
                            "box": [x1, y1, x2, y2],
                            "area": area,
                            "tier": tier
                        })
                        
        dataset.append({
            "path": img_p,
            "filename": img_p.name,
            "width": w,
            "height": h,
            "gt_boxes": boxes
        })
    return dataset

def run_evaluation(model_cfg, dataset):
    model = YOLO(model_cfg["model_path"])
    
    all_det_results = []
    
    # Matching statistics
    det_tp_total = 0
    det_fp_total = 0
    det_fn_total = 0
    
    class_correct_tp_total = 0
    class_confused_total = 0
    
    tier_gt = Counter()
    tier_tp = Counter()
    
    gt_class_counter = Counter()
    pred_class_counter = Counter()
    
    # 4x4 confusion matrix: [gt_class][pred_class]
    confusion_mat = np.zeros((4, 4), dtype=int)
    
    per_image_results = []
    count_errors = []
    sq_errors = []
    signed_biases = []
    
    for item in dataset:
        gt_boxes = item["gt_boxes"]
        
        # Track GT classes and tiers
        for g in gt_boxes:
            gt_class_counter[g["class"]] += 1
            tier_gt[g["tier"]] += 1
            
        res = model.predict(
            source=str(item["path"]),
            conf=model_cfg["conf"],
            iou=model_cfg["iou"],
            agnostic_nms=True,
            imgsz=model_cfg["imgsz"],
            device="cpu",
            verbose=False
        )[0]
        
        preds = []
        if res.boxes is not None and len(res.boxes) > 0:
            for b in res.boxes:
                xyxy = b.xyxy[0].cpu().numpy().tolist()
                c = float(b.conf[0].cpu().numpy())
                cls_id = int(b.cls[0].cpu().numpy())
                preds.append({
                    "class": cls_id,
                    "conf": c,
                    "box": xyxy
                })
                pred_class_counter[cls_id] += 1
                
        # Sort predictions by confidence descending
        preds.sort(key=lambda x: x["conf"], reverse=True)
        
        # Count statistics
        diff = len(preds) - len(gt_boxes)
        count_errors.append(abs(diff))
        sq_errors.append(diff ** 2)
        signed_biases.append(diff)
        
        matched_gt_indices = set()
        matched_pred_indices = set()
        
        img_tp_det = 0
        img_tp_class_correct = 0
        img_class_confused = 0
        
        # Greedy matching by confidence then IoU
        for p_idx, p in enumerate(preds):
            best_iou = 0.0
            best_g_idx = -1
            for g_idx, g in enumerate(gt_boxes):
                if g_idx not in matched_gt_indices:
                    iou = box_iou(p["box"], g["box"])
                    if iou > best_iou:
                        best_iou = iou
                        best_g_idx = g_idx
                        
            if best_iou >= 0.50:
                matched_gt_indices.add(best_g_idx)
                matched_pred_indices.add(p_idx)
                img_tp_det += 1
                
                g_match = gt_boxes[best_g_idx]
                tier_tp[g_match["tier"]] += 1
                confusion_mat[g_match["class"]][p["class"]] += 1
                
                if g_match["class"] == p["class"]:
                    img_tp_class_correct += 1
                else:
                    img_class_confused += 1
                    
        img_fp_det = len(preds) - len(matched_pred_indices)
        img_fn_det = len(gt_boxes) - len(matched_gt_indices)
        
        # Check invariant
        assert img_tp_det + img_fn_det == len(gt_boxes), f"GT invariant failed on {item['filename']}"
        
        det_tp_total += img_tp_det
        det_fp_total += img_fp_det
        det_fn_total += img_fn_det
        class_correct_tp_total += img_tp_class_correct
        class_confused_total += img_class_confused
        
        per_image_results.append({
            "filename": item["filename"],
            "gt_count": len(gt_boxes),
            "pred_count": len(preds),
            "tp_det": img_tp_det,
            "fp_det": img_fp_det,
            "fn_det": img_fn_det,
            "class_correct_tp": img_tp_class_correct,
            "class_confused": img_class_confused,
            "signed_diff": diff
        })
        
    total_gt = sum(len(x["gt_boxes"]) for x in dataset)
    total_preds = sum(x["pred_count"] for x in per_image_results)
    
    # Invariant: GT = det_tp_total + det_fn_total
    assert det_tp_total + det_fn_total == total_gt
    # Invariant: det_tp_total = class_correct_tp_total + class_confused_total
    assert class_correct_tp_total + class_confused_total == det_tp_total
    
    # Localization metrics
    det_precision = det_tp_total / total_preds if total_preds > 0 else 0.0
    det_recall = det_tp_total / total_gt if total_gt > 0 else 0.0
    det_f1 = (2 * det_precision * det_recall) / (det_precision + det_recall) if (det_precision + det_recall) > 0 else 0.0
    
    # Classification-aware metrics (treating class confusion as FP & FN)
    class_tp = class_correct_tp_total
    class_fp = det_fp_total + class_confused_total
    class_fn = det_fn_total + class_confused_total
    class_precision = class_tp / (class_tp + class_fp) if (class_tp + class_fp) > 0 else 0.0
    class_recall = class_tp / (class_tp + class_fn) if (class_tp + class_fn) > 0 else 0.0
    class_f1 = (2 * class_precision * class_recall) / (class_precision + class_recall) if (class_precision + class_recall) > 0 else 0.0
    
    # Count metrics
    mae = float(np.mean(count_errors))
    rmse = float(math.sqrt(np.mean(sq_errors)))
    signed_bias = float(np.mean(signed_biases))
    
    # Tier recall
    small_recall = tier_tp["small"] / tier_gt["small"] if tier_gt["small"] > 0 else 0.0
    medium_recall = tier_tp["medium"] / tier_gt["medium"] if tier_gt["medium"] > 0 else 0.0
    large_recall = tier_tp["large"] / tier_gt["large"] if tier_gt["large"] > 0 else 0.0
    
    # Per-class precision, recall, f1
    per_class_metrics = {}
    for c_idx, c_name in enumerate(CLASSES):
        c_gt = gt_class_counter[c_idx]
        c_pred = pred_class_counter[c_idx]
        c_tp = confusion_mat[c_idx][c_idx]
        # Predictions of this class that weren't matching this class GT
        # Total predicted as c_idx - true c_idx
        c_fp = c_pred - c_tp
        # GT of this class not correctly predicted
        c_fn = c_gt - c_tp
        c_p = c_tp / c_pred if c_pred > 0 else 0.0
        c_r = c_tp / c_gt if c_gt > 0 else 0.0
        c_f = (2 * c_p * c_r) / (c_p + c_r) if (c_p + c_r) > 0 else 0.0
        per_class_metrics[c_name] = {
            "gt": c_gt,
            "pred": c_pred,
            "tp": int(c_tp),
            "fp": int(c_fp),
            "fn": int(c_fn),
            "precision": round(c_p, 4),
            "recall": round(c_r, 4),
            "f1": round(c_f, 4)
        }
        
    return {
        "model_id": model_cfg["id"],
        "name": model_cfg["name"],
        "operating_conf": model_cfg["conf"],
        "total_gt": total_gt,
        "total_preds": total_preds,
        
        # Localization metrics
        "localization": {
            "tp": det_tp_total,
            "fp": det_fp_total,
            "fn": det_fn_total,
            "precision": round(det_precision, 4),
            "recall": round(det_recall, 4),
            "f1": round(det_f1, 4),
            "invariant_verified": (det_tp_total + det_fn_total == total_gt)
        },
        
        # Classification metrics
        "classification": {
            "class_correct_tp": class_correct_tp_total,
            "class_confused_detections": class_confused_total,
            "class_aware_tp": class_tp,
            "class_aware_fp": class_fp,
            "class_aware_fn": class_fn,
            "class_aware_precision": round(class_precision, 4),
            "class_aware_recall": round(class_recall, 4),
            "class_aware_f1": round(class_f1, 4),
            "confusion_matrix": confusion_mat.tolist()
        },
        
        # Counting reliability
        "counting": {
            "mae": round(mae, 3),
            "rmse": round(rmse, 3),
            "signed_bias": round(signed_bias, 3)
        },
        
        # Size tier recall
        "size_stratification": {
            "small_gt": tier_gt["small"],
            "small_tp": tier_tp["small"],
            "small_recall": round(small_recall, 4),
            "medium_gt": tier_gt["medium"],
            "medium_tp": tier_tp["medium"],
            "medium_recall": round(medium_recall, 4),
            "large_gt": tier_gt["large"],
            "large_tp": tier_tp["large"],
            "large_recall": round(large_recall, 4)
        },
        
        "per_class": per_class_metrics,
        "per_image": per_image_results
    }

def main():
    print("=" * 80)
    print("MICROCOUNT AI — PHASE 31 SCIENTIFIC EVALUATION BENCHMARK")
    print("Authoritative Validation Split (21 Images, 68 GT Particles)")
    print("=" * 80)
    
    dataset = load_val_dataset()
    print(f"Loaded {len(dataset)} validation images, total GT = {sum(len(x['gt_boxes']) for x in dataset)}")
    
    all_results = {}
    for cfg in CONFIGS:
        print(f"\nEvaluating: {cfg['name']} (conf={cfg['conf']})...")
        t0 = time.time()
        res = run_evaluation(cfg, dataset)
        dt = time.time() - t0
        all_results[cfg["id"]] = res
        
        loc = res["localization"]
        cls_m = res["classification"]
        cnt = res["counting"]
        sizes = res["size_stratification"]
        
        print(f"  Total Predictions: {res['total_preds']} | GT: {res['total_gt']}")
        print(f"  [Localization] TP: {loc['tp']} | FP: {loc['fp']} | FN: {loc['fn']} (GT=TP+FN: {loc['invariant_verified']})")
        print(f"  [Localization] Precision: {loc['precision']:.4f} | Recall: {loc['recall']:.4f} | F1: {loc['f1']:.4f}")
        print(f"  [Class-Aware] Correct TP: {cls_m['class_correct_tp']} | Class Confused: {cls_m['class_confused_detections']}")
        print(f"  [Class-Aware] Precision: {cls_m['class_aware_precision']:.4f} | Recall: {cls_m['class_aware_recall']:.4f} | F1: {cls_m['class_aware_f1']:.4f}")
        print(f"  [Counting] MAE: {cnt['mae']:.2f} | RMSE: {cnt['rmse']:.2f} | Bias: {cnt['signed_bias']:+.2f}")
        print(f"  [Sizes] Small Recall: {sizes['small_recall']:.1%} ({sizes['small_tp']}/{sizes['small_gt']}) | Med: {sizes['medium_recall']:.1%} | Large: {sizes['large_recall']:.1%}")
        print(f"  Time taken: {dt:.2f}s")
        
    out_path = DATA_DIR / "reports" / "phase31_scientific_evaluation_results.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(all_results, f, indent=2)
    print(f"\nSaved full benchmark results to {out_path}")

if __name__ == "__main__":
    main()
