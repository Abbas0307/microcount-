"""
MicroCount AI — Phase 15: Task 6 - Model Calibration & Operating Point Optimization
Evaluates:
1. Expected Calibration Error (ECE) and reliability binning across 10 confidence intervals
   on strictly VALIDATION data (conf 0.0 to 1.0).
2. Distinguishes uncalibrated sigmoid confidence logits from Bayesian posterior probabilities.
3. Freezes the optimal operating point based purely on VALIDATION criteria (maximizing F1 and minimizing MAE).
4. Evaluates the locked test set ONLY AFTER the operating point has been frozen on validation data.
"""

import os
import sys
import json
import numpy as np
from pathlib import Path
from ultralytics import YOLO

sys.path.append(os.path.abspath("training"))
from standard_metrics_engine import (
    load_ground_truth,
    run_model_inference,
    evaluate_operating_point,
    calc_box_iou,
    CLASSES
)

BASE_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = BASE_DIR / "data" / "reports"
VAL_IMG_DIR = BASE_DIR / "data" / "real" / "split" / "val" / "images"
VAL_LBL_DIR = BASE_DIR / "data" / "real" / "split" / "val" / "labels"
TEST_IMG_DIR = BASE_DIR / "data" / "real" / "split" / "test" / "images"
TEST_LBL_DIR = BASE_DIR / "data" / "real" / "split" / "test" / "labels"
OUTPUT_REPORT = REPORTS_DIR / "phase15_calibration_and_operating_point.json"

def compute_ece_and_reliability(dataset, model, conf_thresh=0.001, n_bins=10):
    """
    Computes Expected Calibration Error (ECE) on object detections.
    For object detection:
    A predicted bounding box is considered an empirical True Positive (accuracy = 1.0)
    if it matches an unmatched ground-truth box with IoU >= 0.50 and matching class.
    Otherwise accuracy = 0.0.
    """
    preds_by_img = run_model_inference(model, dataset, conf_thresh=conf_thresh, nms_iou=0.40, imgsz=416)
    
    all_confs = []
    all_accuracies = []
    
    for item, pred_list in zip(dataset, preds_by_img):
        gt_boxes = item["gt_boxes"]
        matched_gt = set()
        
        for p in pred_list:
            conf = float(p["conf"])
            best_iou = 0.0
            best_g_idx = -1
            for g_idx, g in enumerate(gt_boxes):
                if g_idx in matched_gt or g["cls"] != p["cls"]:
                    continue
                iou = calc_box_iou(p["box"], g["box"])
                if iou >= 0.50 and iou > best_iou:
                    best_iou = iou
                    best_g_idx = g_idx
                    
            if best_g_idx >= 0:
                matched_gt.add(best_g_idx)
                all_confs.append(conf)
                all_accuracies.append(1.0)
            else:
                all_confs.append(conf)
                all_accuracies.append(0.0)
                
    if not all_confs:
        return 0.0, []
        
    confs = np.array(all_confs)
    accs = np.array(all_accuracies)
    
    bin_boundaries = np.linspace(0.0, 1.0, n_bins + 1)
    bin_records = []
    ece = 0.0
    total_samples = len(confs)
    
    for i in range(n_bins):
        b_low = bin_boundaries[i]
        b_high = bin_boundaries[i + 1]
        mask = (confs >= b_low) & (confs < b_high if i < n_bins - 1 else confs <= b_high)
        n_in_bin = int(np.sum(mask))
        
        if n_in_bin > 0:
            avg_conf = float(np.mean(confs[mask]))
            avg_acc = float(np.mean(accs[mask]))
            gap = abs(avg_acc - avg_conf)
            weight = n_in_bin / total_samples
            ece += weight * gap
            bin_records.append({
                "bin_interval": f"[{b_low:.1f}, {b_high:.1f})",
                "sample_count": n_in_bin,
                "confidence_mean": round(avg_conf, 4),
                "accuracy_mean": round(avg_acc, 4),
                "calibration_gap": round(gap, 4),
                "weight": round(weight, 4)
            })
        else:
            bin_records.append({
                "bin_interval": f"[{b_low:.1f}, {b_high:.1f})",
                "sample_count": 0,
                "confidence_mean": round((b_low + b_high) / 2, 4),
                "accuracy_mean": 0.0,
                "calibration_gap": 0.0,
                "weight": 0.0
            })
            
    return round(float(ece), 4), bin_records

def optimize_operating_point():
    print("="*80)
    print("TASK 6: CONFIDENCE CALIBRATION & VALIDATION OPERATING POINT SELECTION")
    print("="*80)
    
    val_ds = load_ground_truth(VAL_IMG_DIR, VAL_LBL_DIR)
    test_ds = load_ground_truth(TEST_IMG_DIR, TEST_LBL_DIR)
    
    v3_model = YOLO(str(BASE_DIR / "models" / "microcount_yolo_real_v3_robust.pt"))
    hn_model = YOLO(str(BASE_DIR / "models" / "microcount_yolo_hard_negative.pt"))
    
    # 1. Measure Expected Calibration Error on Validation Set
    print("\nMeasuring ECE on Validation Set...")
    ece_v3, bins_v3 = compute_ece_and_reliability(val_ds, v3_model)
    ece_hn, bins_hn = compute_ece_and_reliability(val_ds, hn_model)
    
    print(f"Candidate v3 Validation ECE: {ece_v3*100:.2f}%")
    print(f"Model B (Hard-Neg) Validation ECE: {ece_hn*100:.2f}%")
    
    # 2. Operating Point Selection on Validation Data Only
    # Sweep thresholds to select the optimal point that balances F1 and counting MAE
    val_sweep_thresholds = [0.005, 0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.08, 0.10, 0.15]
    best_v3_val = None
    best_hn_val = None
    
    print("\n--- Validation Sweep for Freezing Operating Point ---")
    for c in val_sweep_thresholds:
        # v3
        p_v3 = run_model_inference(v3_model, val_ds, conf_thresh=c, nms_iou=0.40, imgsz=416)
        r_v3 = evaluate_operating_point(val_ds, p_v3, iou_thresh=0.50)
        score_v3 = r_v3["f1_score"] - 0.01 * r_v3["counting"]["mae_per_image"]
        if best_v3_val is None or score_v3 > best_v3_val["score"]:
            best_v3_val = {"conf": c, "f1": r_v3["f1_score"], "prec": r_v3["precision"], "rec": r_v3["recall"], "mae": r_v3["counting"]["mae_per_image"], "score": score_v3}
            
        # hn
        p_hn = run_model_inference(hn_model, val_ds, conf_thresh=c, nms_iou=0.40, imgsz=416)
        r_hn = evaluate_operating_point(val_ds, p_hn, iou_thresh=0.50)
        score_hn = r_hn["f1_score"] - 0.01 * r_hn["counting"]["mae_per_image"]
        if best_hn_val is None or score_hn > best_hn_val["score"]:
            best_hn_val = {"conf": c, "f1": r_hn["f1_score"], "prec": r_hn["precision"], "rec": r_hn["recall"], "mae": r_hn["counting"]["mae_per_image"], "score": score_hn}

    print(f"Selected Frozen Operating Point on Validation Set:")
    print(f"  Candidate v3: Frozen Conf = {best_v3_val['conf']} (Val F1={best_v3_val['f1']*100:.1f}%, MAE={best_v3_val['mae']})")
    print(f"  Model B (HN): Frozen Conf = {best_hn_val['conf']} (Val F1={best_hn_val['f1']*100:.1f}%, MAE={best_hn_val['mae']})")
    
    # 3. Evaluate Frozen Operating Point on Locked Test Set
    print("\n--- Evaluating Frozen Operating Points on Locked Independent Test Set ---")
    # v3 at historical operating point (conf=0.005) AND at validated frozen point
    v3_test_005 = evaluate_operating_point(test_ds, run_model_inference(v3_model, test_ds, conf_thresh=0.005, nms_iou=0.40, imgsz=416), iou_thresh=0.50)
    v3_test_frozen = evaluate_operating_point(test_ds, run_model_inference(v3_model, test_ds, conf_thresh=best_v3_val["conf"], nms_iou=0.40, imgsz=416), iou_thresh=0.50)
    
    # Model B at historical conf=0.005 AND at validated frozen point
    hn_test_005 = evaluate_operating_point(test_ds, run_model_inference(hn_model, test_ds, conf_thresh=0.005, nms_iou=0.40, imgsz=416), iou_thresh=0.50)
    hn_test_frozen = evaluate_operating_point(test_ds, run_model_inference(hn_model, test_ds, conf_thresh=best_hn_val["conf"], nms_iou=0.40, imgsz=416), iou_thresh=0.50)
    
    print(f"Candidate v3 on Locked Test (Conf=0.005): TP={v3_test_005['total_tp']}, FP={v3_test_005['total_fp']}, Prec={v3_test_005['precision']*100:.1f}%, Rec={v3_test_005['recall']*100:.1f}%, MAE={v3_test_005['counting']['mae_per_image']}")
    print(f"Candidate v3 on Locked Test (Frozen Conf={best_v3_val['conf']}): TP={v3_test_frozen['total_tp']}, FP={v3_test_frozen['total_fp']}, Prec={v3_test_frozen['precision']*100:.1f}%, Rec={v3_test_frozen['recall']*100:.1f}%, MAE={v3_test_frozen['counting']['mae_per_image']}")
    
    print(f"Model B (HN) on Locked Test (Conf=0.005): TP={hn_test_005['total_tp']}, FP={hn_test_005['total_fp']}, Prec={hn_test_005['precision']*100:.1f}%, Rec={hn_test_005['recall']*100:.1f}%, MAE={hn_test_005['counting']['mae_per_image']}")
    print(f"Model B (HN) on Locked Test (Frozen Conf={best_hn_val['conf']}): TP={hn_test_frozen['total_tp']}, FP={hn_test_frozen['total_fp']}, Prec={hn_test_frozen['precision']*100:.1f}%, Rec={hn_test_frozen['recall']*100:.1f}%, MAE={hn_test_frozen['counting']['mae_per_image']}")

    payload = {
        "task": "TASK 6: Model Calibration and Operating Point Selection",
        "scientific_disclaimer": "Uncalibrated YOLO sigmoid outputs are monotonic ranking scores, not Bayesian posterior probabilities. Operating points are selected strictly on validation data to prevent data leakage.",
        "expected_calibration_error": {
            "candidate_v3_val_ece": ece_v3,
            "candidate_v3_reliability_bins": bins_v3,
            "model_b_hard_neg_val_ece": ece_hn,
            "model_b_reliability_bins": bins_hn
        },
        "validation_selected_operating_points": {
            "candidate_v3": best_v3_val,
            "model_b_hard_negative": best_hn_val
        },
        "locked_test_evaluation": {
            "candidate_v3_at_conf_005": {
                "tp": v3_test_005["total_tp"],
                "fp": v3_test_005["total_fp"],
                "fn": 655 - v3_test_005["total_tp"],
                "precision": round(v3_test_005["precision"] * 100.0, 2),
                "recall": round(v3_test_005["recall"] * 100.0, 2),
                "f1_score": round(v3_test_005["f1_score"] * 100.0, 2),
                "mae": v3_test_005["counting"]["mae_per_image"]
            },
            "candidate_v3_at_frozen_val_point": {
                "conf": best_v3_val["conf"],
                "tp": v3_test_frozen["total_tp"],
                "fp": v3_test_frozen["total_fp"],
                "fn": 655 - v3_test_frozen["total_tp"],
                "precision": round(v3_test_frozen["precision"] * 100.0, 2),
                "recall": round(v3_test_frozen["recall"] * 100.0, 2),
                "f1_score": round(v3_test_frozen["f1_score"] * 100.0, 2),
                "mae": v3_test_frozen["counting"]["mae_per_image"]
            },
            "model_b_at_conf_005": {
                "tp": hn_test_005["total_tp"],
                "fp": hn_test_005["total_fp"],
                "fn": 655 - hn_test_005["total_tp"],
                "precision": round(hn_test_005["precision"] * 100.0, 2),
                "recall": round(hn_test_005["recall"] * 100.0, 2),
                "f1_score": round(hn_test_005["f1_score"] * 100.0, 2),
                "mae": hn_test_005["counting"]["mae_per_image"]
            },
            "model_b_at_frozen_val_point": {
                "conf": best_hn_val["conf"],
                "tp": hn_test_frozen["total_tp"],
                "fp": hn_test_frozen["total_fp"],
                "fn": 655 - hn_test_frozen["total_tp"],
                "precision": round(hn_test_frozen["precision"] * 100.0, 2),
                "recall": round(hn_test_frozen["recall"] * 100.0, 2),
                "f1_score": round(hn_test_frozen["f1_score"] * 100.0, 2),
                "mae": hn_test_frozen["counting"]["mae_per_image"]
            }
        }
    }

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_REPORT, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    print(f"\nCalibration & operating point report saved to: {OUTPUT_REPORT}")
    return payload

if __name__ == "__main__":
    optimize_operating_point()
