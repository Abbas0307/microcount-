"""
MicroCount AI — Phase 28 Baseline & Reproducible Evaluation Engine
Evaluates all 4 locked production/reference checkpoints on the authoritative 21 validation images.
Excludes locked test set completely.
"""

import sys
import os
import json
import time
import math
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
REPORTS_DIR = DATA_DIR / "reports" / "phase28_accuracy_optimization"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

CLASSES = ["Fibre", "Fragment", "Film", "Pellet"]

MODELS = [
    {
        "id": "production_baseline",
        "name": "Synthetic Baseline v1",
        "checkpoint": "microcount_yolo_trained.pt",
        "role": "Production Baseline Active",
        "default_conf": 0.25,
        "arch": "YOLO11-Nano (Standard Stride 8/16/32)"
    },
    {
        "id": "candidate_v3",
        "name": "Candidate v3 (Laboratory Reference)",
        "checkpoint": "microcount_yolo_real_v3_robust.pt",
        "role": "Laboratory Reference Standard",
        "default_conf": 0.005,
        "arch": "YOLO11-Nano (Trained on Real Images)"
    },
    {
        "id": "model_b",
        "name": "Model B (Hard-Negative)",
        "checkpoint": "microcount_yolo_hard_negative.pt",
        "role": "High-Recall / Hard-Negative Standard",
        "default_conf": 0.005,
        "arch": "YOLO11-Nano (Trained with Negative Sampling)"
    },
    {
        "id": "p2_gpu",
        "name": "YOLO11n-P2 GPU Checkpoint",
        "checkpoint": "microcount_yolo11n_p2_gpu_trained.pt",
        "role": "Experimental Research Candidate",
        "default_conf": 0.005,
        "arch": "YOLO11n-P2 (Stride 4 Feature Head)"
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

def load_validation_dataset():
    images = sorted(list(VAL_IMG_DIR.glob("*.png")))
    dataset = []
    total_gt = 0
    small_gt = 0
    large_gt = 0
    blank_images = 0
    
    for img_p in images:
        img = cv2.imread(str(img_p))
        if img is None:
            continue
        h, w = img.shape[:2]
        is_blank = img_p.name.startswith("HN_")
        if is_blank:
            blank_images += 1
            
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
                        is_small = area < 1024.0 # < 32x32 px
                        boxes.append({
                            "class": cls_id,
                            "box": [x1, y1, x2, y2],
                            "area": area,
                            "is_small": is_small
                        })
                        total_gt += 1
                        if is_small:
                            small_gt += 1
                        else:
                            large_gt += 1
                            
        dataset.append({
            "path": img_p,
            "filename": img_p.name,
            "width": w,
            "height": h,
            "is_blank": is_blank,
            "gt_boxes": boxes
        })
        
    return dataset, {
        "total_images": len(dataset),
        "blank_images": blank_images,
        "specimen_images": len(dataset) - blank_images,
        "total_gt": total_gt,
        "small_gt": small_gt,
        "large_gt": large_gt
    }

def run_predictions(model, dataset, conf=0.005, iou=0.45, imgsz=416, device="cpu"):
    predictions_by_img = []
    latencies = []
    
    for item in dataset:
        t0 = time.perf_counter()
        res = model.predict(
            source=str(item["path"]),
            conf=conf,
            iou=iou,
            agnostic_nms=True,
            imgsz=imgsz,
            device=device,
            verbose=False
        )[0]
        dt = (time.perf_counter() - t0) * 1000.0
        latencies.append(dt)
        
        preds = []
        if res.boxes is not None and len(res.boxes) > 0:
            for b in res.boxes:
                xyxy = b.xyxy[0].cpu().numpy().tolist()
                c = float(b.conf[0].cpu().numpy())
                cls_id = int(b.cls[0].cpu().numpy())
                preds.append({
                    "class": cls_id,
                    "conf": c,
                    "box": xyxy,
                    "area": (xyxy[2] - xyxy[0]) * (xyxy[3] - xyxy[1])
                })
        preds.sort(key=lambda x: x["conf"], reverse=True)
        predictions_by_img.append(preds)
        
    return predictions_by_img, float(np.mean(latencies))

def evaluate_predictions(dataset, preds_by_img, iou_thresh=0.50):
    total_tp = 0
    total_fp = 0
    total_fn = 0
    
    small_tp = 0
    small_fn = 0
    large_tp = 0
    large_fn = 0
    
    blank_fp = 0
    blank_images_count = 0
    
    class_tp = Counter()
    class_fp = Counter()
    class_fn = Counter()
    class_gt = Counter()
    class_pred = Counter()
    
    count_errors = []
    sq_errors = []
    signed_biases = []
    
    for item, preds in zip(dataset, preds_by_img):
        gt_boxes = item["gt_boxes"]
        is_blank = item["is_blank"]
        if is_blank:
            blank_images_count += 1
            blank_fp += len(preds)
            
        gt_pred_diff = len(preds) - len(gt_boxes)
        count_errors.append(abs(gt_pred_diff))
        sq_errors.append(gt_pred_diff ** 2)
        signed_biases.append(gt_pred_diff)
        
        for g in gt_boxes:
            class_gt[g["class"]] += 1
        for p in preds:
            class_pred[p["class"]] += 1
            
        matched_gt = set()
        matched_preds = set()
        
        # Greedy matching by IoU
        for p_idx, p in enumerate(preds):
            best_iou = 0.0
            best_g_idx = -1
            for g_idx, g in enumerate(gt_boxes):
                if g_idx not in matched_gt and g["class"] == p["class"]:
                    iou = box_iou(p["box"], g["box"])
                    if iou > best_iou:
                        best_iou = iou
                        best_g_idx = g_idx
                        
            if best_iou >= iou_thresh:
                matched_gt.add(best_g_idx)
                matched_preds.add(p_idx)
                total_tp += 1
                class_tp[p["class"]] += 1
                if gt_boxes[best_g_idx]["is_small"]:
                    small_tp += 1
                else:
                    large_tp += 1
            else:
                total_fp += 1
                class_fp[p["class"]] += 1
                
        # Unmatched ground truth = FN
        for g_idx, g in enumerate(gt_boxes):
            if g_idx not in matched_gt:
                total_fn += 1
                class_fn[g["class"]] += 1
                if g["is_small"]:
                    small_fn += 1
                else:
                    large_fn += 1
                    
    precision = total_tp / (total_tp + total_fp) if (total_tp + total_fp) > 0 else 0.0
    recall = total_tp / (total_tp + total_fn) if (total_tp + total_fn) > 0 else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0
    
    small_recall = small_tp / (small_tp + small_fn) if (small_tp + small_fn) > 0 else 0.0
    large_recall = large_tp / (large_tp + large_fn) if (large_tp + large_fn) > 0 else 0.0
    blank_fp_rate = blank_fp / blank_images_count if blank_images_count > 0 else 0.0
    
    mae = float(np.mean(count_errors))
    rmse = float(math.sqrt(np.mean(sq_errors)))
    signed_bias = float(np.mean(signed_biases))
    
    per_class = {}
    for c_id, c_name in enumerate(CLASSES):
        c_tp = class_tp[c_id]
        c_fp = class_fp[c_id]
        c_fn = class_fn[c_id]
        c_gt = class_gt[c_id]
        c_prec = c_tp / (c_tp + c_fp) if (c_tp + c_fp) > 0 else 0.0
        c_rec = c_tp / (c_tp + c_fn) if (c_tp + c_fn) > 0 else 0.0
        c_f1 = 2 * c_prec * c_rec / (c_prec + c_rec) if (c_prec + c_rec) > 0 else 0.0
        per_class[c_name] = {
            "gt": c_gt,
            "pred": class_pred[c_id],
            "tp": c_tp,
            "fp": c_fp,
            "fn": c_fn,
            "precision": round(c_prec, 4),
            "recall": round(c_rec, 4),
            "f1": round(c_f1, 4)
        }
        
    return {
        "tp": total_tp,
        "fp": total_fp,
        "fn": total_fn,
        "total_preds": sum(len(p) for p in preds_by_img),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
        "small_recall": round(small_recall, 4),
        "large_recall": round(large_recall, 4),
        "blank_fp_rate": round(blank_fp_rate, 4),
        "total_blank_fps": blank_fp,
        "count_mae": round(mae, 2),
        "count_rmse": round(rmse, 2),
        "signed_bias": round(signed_bias, 2),
        "per_class": per_class
    }

def main():
    print("=" * 80)
    print("MICROCOUNT AI — PHASE 28 REPRODUCIBLE BASELINE EVALUATION")
    print("Authoritative Validation Dataset Only (Excluding Locked Test)")
    print("=" * 80)
    
    dataset, meta = load_validation_dataset()
    print(f"Validation images loaded: {meta['total_images']} total ({meta['specimen_images']} genuine, {meta['blank_images']} blanks)")
    print(f"Total validation ground truth: {meta['total_gt']} particles")
    print(f"   Small (<32x32 px): {meta['small_gt']} ({meta['small_gt']/meta['total_gt']*100:.1f}%)")
    print(f"   Medium/Large (>=32x32 px): {meta['large_gt']} ({meta['large_gt']/meta['total_gt']*100:.1f}%)")
    print("-" * 80)
    
    results = {}
    
    for m in MODELS:
        m_path = MODELS_DIR / m["checkpoint"]
        if not m_path.exists():
            print(f"Checkpoint missing: {m_path}")
            continue
            
        print(f"\nEvaluating: {m['name']} ({m['checkpoint']})...")
        model = YOLO(str(m_path))
        
        # 1. At fixed default operating threshold
        preds, latency_cpu = run_predictions(model, dataset, conf=m["default_conf"], iou=0.45, imgsz=416, device="cpu")
        eval_res = evaluate_predictions(dataset, preds)
        eval_res["latency_ms_cpu"] = round(latency_cpu, 1)
        
        # 2. Operating sweep on validation
        sweep = {}
        for c_th in [0.001, 0.005, 0.01, 0.025, 0.05, 0.10, 0.20, 0.30, 0.50]:
            p_sweep, _ = run_predictions(model, dataset, conf=c_th, iou=0.45, imgsz=416, device="cpu")
            sweep[str(c_th)] = evaluate_predictions(dataset, p_sweep)
            
        results[m["id"]] = {
            "model_info": m,
            "operating_point": eval_res,
            "confidence_sweep": sweep
        }
        
        op = eval_res
        print(f"  Fixed Conf {m['default_conf']}: TP={op['tp']}, FP={op['fp']}, FN={op['fn']} | "
              f"P={op['precision']*100:.1f}%, R={op['recall']*100:.1f}%, F1={op['f1']:.4f} | "
              f"Small Rec={op['small_recall']*100:.1f}%, Blank FPs={op['total_blank_fps']} | "
              f"MAE={op['count_mae']:.1f}, RMSE={op['count_rmse']:.1f}, Bias={op['signed_bias']:+.1f}")
        
    out_file = REPORTS_DIR / "phase28_validation_baseline_results.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print(f"\nSaved baseline evaluation results to: {out_file}")

if __name__ == "__main__":
    main()
