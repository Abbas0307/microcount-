"""
MICROCOUNT AI — Phase 21: Locked Test Set Final Evaluation Engine
Evaluates:
  1. Phase 20 P2 Best Candidate (models/microcount_yolo11n_p2_gpu_trained.pt)
  2. Candidate v3 Reference (models/microcount_yolo_real_v3_robust.pt)
  3. Model B Hard-Negative Standard (models/microcount_yolo_hard_negative.pt)

Across the 14 locked test images (655 ground truth annotations).
All evaluations use strictly frozen thresholds determined on validation data only.
"""

import sys
import os
import json
import time
import math
from pathlib import Path
import numpy as np
from PIL import Image
from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "real_with_hard_negatives"
TEST_IMG_DIR = DATA_DIR / "test" / "images"
TEST_LBL_DIR = DATA_DIR / "test" / "labels"
REPORTS_DIR = BASE_DIR / "data" / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

CLASS_NAMES = {0: "Fibre", 1: "Fragment", 2: "Film", 3: "Pellet"}

def box_iou(b1, b2):
    # b1, b2: [xmin, ymin, xmax, ymax] normalized [0, 1]
    x1 = max(b1[0], b2[0])
    y1 = max(b1[1], b2[1])
    x2 = min(b1[2], b2[2])
    y2 = min(b1[3], b2[3])
    inter = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    a1 = (b1[2] - b1[0]) * (b1[3] - b1[1])
    a2 = (b2[2] - b2[0]) * (b2[3] - b2[1])
    union = a1 + a2 - inter
    return inter / union if union > 0 else 0.0

def load_locked_test_ground_truth():
    gt = {}
    total = 0
    img_files = sorted(list(TEST_IMG_DIR.glob("*.png")))
    assert len(img_files) == 14, f"Expected 14 test images, found {len(img_files)}"
    
    for img_p in img_files:
        lbl_p = TEST_LBL_DIR / f"{img_p.stem}.txt"
        assert lbl_p.exists(), f"Missing label file {lbl_p}"
        boxes = []
        with open(lbl_p, "r", encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split()
                if not parts:
                    continue
                c = int(parts[0])
                xc, yc, w, h = map(float, parts[1:5])
                boxes.append({
                    "class": c,
                    "box": [xc - w/2, yc - h/2, xc + w/2, yc + h/2]
                })
        gt[img_p.name] = boxes
        total += len(boxes)
    assert total == 655, f"Expected 655 GT particles, found {total}"
    return gt

def evaluate_model_on_test(model_path, conf_thresh, model_label, iou_thresh=0.5):
    print(f"\n--- Evaluating {model_label} (conf={conf_thresh}, iou={iou_thresh}) ---")
    model = YOLO(str(model_path))
    gt_data = load_locked_test_ground_truth()
    
    per_image_results = []
    latencies = []
    
    total_tp = 0
    total_fp = 0
    total_fn = 0
    total_pred = 0
    total_gt = 655
    
    per_class_stats = {c: {"tp": 0, "fp": 0, "fn": 0, "gt": 0, "pred": 0} for c in CLASS_NAMES}
    
    for img_p in sorted(TEST_IMG_DIR.glob("*.png")):
        t0 = time.perf_counter()
        results = model.predict(
            str(img_p),
            conf=conf_thresh,
            imgsz=416,
            device="cuda:0",
            verbose=False
        )[0]
        t1 = time.perf_counter()
        latencies.append((t1 - t0) * 1000.0) # ms
        
        preds = []
        for box in results.boxes:
            c = int(box.cls[0].item())
            cf = float(box.conf[0].item())
            xyxy = box.xyxy[0].tolist()
            w_img, h_img = results.orig_shape[1], results.orig_shape[0]
            preds.append({
                "class": c,
                "conf": cf,
                "box": [xyxy[0] / w_img, xyxy[1] / h_img, xyxy[2] / w_img, xyxy[3] / h_img]
            })
        
        # Sort predictions by confidence descending for greedy matching
        preds.sort(key=lambda x: x["conf"], reverse=True)
        gt_boxes = gt_data[img_p.name]
        
        # Track GT matches
        matched_gt = set()
        img_tp = 0
        img_fp = 0
        
        for g in gt_boxes:
            per_class_stats[g["class"]]["gt"] += 1
            
        for p in preds:
            per_class_stats[p["class"]]["pred"] += 1
            best_iou = 0.0
            best_gt_idx = -1
            for g_idx, g in enumerate(gt_boxes):
                if g_idx in matched_gt or g["class"] != p["class"]:
                    continue
                iou = box_iou(p["box"], g["box"])
                if iou > best_iou:
                    best_iou = iou
                    best_gt_idx = g_idx
            
            if best_iou >= iou_thresh and best_gt_idx >= 0:
                img_tp += 1
                matched_gt.add(best_gt_idx)
                per_class_stats[p["class"]]["tp"] += 1
            else:
                img_fp += 1
                per_class_stats[p["class"]]["fp"] += 1
                
        img_fn = len(gt_boxes) - len(matched_gt)
        for g_idx, g in enumerate(gt_boxes):
            if g_idx not in matched_gt:
                per_class_stats[g["class"]]["fn"] += 1
                
        total_tp += img_tp
        total_fp += img_fp
        total_fn += img_fn
        total_pred += len(preds)
        
        gt_cnt = len(gt_boxes)
        pred_cnt = len(preds)
        signed_err = pred_cnt - gt_cnt
        abs_err = abs(signed_err)
        
        per_image_results.append({
            "image": img_p.name,
            "ground_truth": gt_cnt,
            "predicted": pred_cnt,
            "tp": img_tp,
            "fp": img_fp,
            "fn": img_fn,
            "signed_error": signed_err,
            "abs_error": abs_err,
            "sq_error": signed_err ** 2,
            "latency_ms": round((t1 - t0) * 1000.0, 2)
        })

    # Global Detection Metrics
    prec = (total_tp / (total_tp + total_fp) * 100.0) if (total_tp + total_fp) > 0 else 0.0
    rec = (total_tp / (total_tp + total_fn) * 100.0) if (total_tp + total_fn) > 0 else 0.0
    f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
    
    # Counting Metrics
    abs_errs = [r["abs_error"] for r in per_image_results]
    signed_errs = [r["signed_error"] for r in per_image_results]
    sq_errs = [r["sq_error"] for r in per_image_results]
    
    mae = sum(abs_errs) / len(abs_errs)
    rmse = math.sqrt(sum(sq_errs) / len(sq_errs))
    mean_signed_bias = sum(signed_errs) / len(signed_errs)
    mean_latency = sum(latencies) / len(latencies)
    
    # Class breakdown
    class_report = {}
    for c, name in CLASS_NAMES.items():
        st = per_class_stats[c]
        c_tp, c_fp, c_fn = st["tp"], st["fp"], st["fn"]
        c_p = (c_tp / (c_tp + c_fp) * 100.0) if (c_tp + c_fp) > 0 else 0.0
        c_r = (c_tp / (c_tp + c_fn) * 100.0) if (c_tp + c_fn) > 0 else 0.0
        c_f1 = (2 * c_p * c_r / (c_p + c_r)) if (c_p + c_r) > 0 else 0.0
        class_report[name] = {
            "gt_instances": st["gt"],
            "pred_instances": st["pred"],
            "tp": c_tp,
            "fp": c_fp,
            "fn": c_fn,
            "precision": round(c_p, 2),
            "recall": round(c_r, 2),
            "f1": round(c_f1, 2)
        }

    return {
        "model_label": model_label,
        "model_file": Path(model_path).name,
        "confidence_threshold": conf_thresh,
        "iou_threshold": iou_thresh,
        "total_ground_truth": total_gt,
        "total_predicted": total_pred,
        "tp": total_tp,
        "fp": total_fp,
        "fn": total_fn,
        "precision": round(prec, 2),
        "recall": round(rec, 2),
        "f1": round(f1, 2),
        "count_mae": round(mae, 2),
        "count_rmse": round(rmse, 2),
        "mean_signed_bias": round(mean_signed_bias, 2),
        "mean_latency_ms": round(mean_latency, 2),
        "class_breakdown": class_report,
        "per_image_results": per_image_results
    }

def run_ultralytics_test_val(model_path, model_label):
    # Runs model.val(split='test') with standard settings to obtain official mAP50 and mAP50-95
    model = YOLO(str(model_path))
    val_res = model.val(
        data=str(BASE_DIR / "data" / "real_with_hard_negatives_local.yaml"),
        split="test",
        imgsz=416,
        batch=1,
        device="cuda:0",
        plots=False,
        save=False,
        verbose=False
    )
    return {
        "model_label": model_label,
        "mAP50": round(float(val_res.box.map50) * 100.0, 2),
        "mAP50_95": round(float(val_res.box.map) * 100.0, 2),
        "val_precision": round(float(val_res.box.p.mean()) * 100.0, 2) if hasattr(val_res.box.p, 'mean') else 0.0,
        "val_recall": round(float(val_res.box.r.mean()) * 100.0, 2) if hasattr(val_res.box.r, 'mean') else 0.0,
    }

def main():
    print("================================================================================")
    print("MICROCOUNT AI PHASE 21 — OFFICIAL LOCKED TEST EVALUATION (14 IMAGES, 655 GT)")
    print("================================================================================")
    
    models_config = [
        # (Label, Path, Operating Point, Selection Method)
        ("P2_GPU_Best_Calibrated", BASE_DIR / "models" / "microcount_yolo11n_p2_gpu_trained.pt", 0.250, "Validation Peak F1"),
        ("P2_GPU_Best_Common", BASE_DIR / "models" / "microcount_yolo11n_p2_gpu_trained.pt", 0.005, "Common Benchmark Baseline"),
        ("Candidate_v3_Calibrated", BASE_DIR / "models" / "microcount_yolo_real_v3_robust.pt", 0.040, "Validation Operating Point"),
        ("Candidate_v3_Common", BASE_DIR / "models" / "microcount_yolo_real_v3_robust.pt", 0.005, "Common Benchmark Baseline"),
        ("Model_B_Calibrated", BASE_DIR / "models" / "microcount_yolo_hard_negative.pt", 0.020, "Validation Operating Point"),
        ("Model_B_Common", BASE_DIR / "models" / "microcount_yolo_hard_negative.pt", 0.005, "Common Benchmark Baseline"),
    ]
    
    evaluation_results = {}
    for label, path, conf, method in models_config:
        res = evaluate_model_on_test(path, conf_thresh=conf, model_label=label)
        res["selection_method"] = method
        evaluation_results[label] = res
        print(f"[{label}] P={res['precision']}%, R={res['recall']}%, F1={res['f1']}%, MAE={res['count_mae']}, RMSE={res['count_rmse']}, Bias={res['mean_signed_bias']}")

    print("\n--- Running Ultralytics Official mAP on Locked Test Split ---")
    map_results = {}
    for label, path in [
        ("P2_GPU_Best", BASE_DIR / "models" / "microcount_yolo11n_p2_gpu_trained.pt"),
        ("Candidate_v3", BASE_DIR / "models" / "microcount_yolo_real_v3_robust.pt"),
        ("Model_B", BASE_DIR / "models" / "microcount_yolo_hard_negative.pt"),
    ]:
        m_res = run_ultralytics_test_val(path, label)
        map_results[label] = m_res
        print(f"[{label}] mAP50 = {m_res['mAP50']}%, mAP50-95 = {m_res['mAP50_95']}%")

    output_data = {
        "evaluation_summary": evaluation_results,
        "official_map_results": map_results
    }
    
    out_file = REPORTS_DIR / "phase21_locked_test_evaluation.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(output_data, f, indent=2)
    print(f"\nAll locked test results successfully saved to: {out_file}")

if __name__ == "__main__":
    main()
