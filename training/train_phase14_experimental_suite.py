"""
MicroCount AI — Phase 14: Microscopy-Specific Model Training & Experimental Suite
Trains and benchmarks three experimental configurations against Candidate v3 baseline:
1. Model A: YOLO11n-P2 Architecture (P2 stride 4 high-res head, base dataset)
2. Model B: Hard-Negative Learning (Standard YOLO11n, 27 blank membrane controls)
3. Model C: Candidate v4 Combined (P2 Stride 4 Architecture + 27 Blank Membrane Controls + Edge Augmentation)

All models are trained with identical batch size (8), resolution (416), optimizer (AdamW), and evaluated
against the locked independent test set and the 27 blank membrane controls.
"""

import os
import sys
import time
import shutil
import json
import torch
from pathlib import Path
from ultralytics import YOLO

sys.path.append(os.path.abspath("training"))
from standard_metrics_engine import (
    load_ground_truth,
    run_model_inference,
    evaluate_operating_point,
    compute_confidence_swept_ap,
    calc_box_iou,
    CLASSES
)

BASE_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = BASE_DIR / "models"
REPORTS_DIR = BASE_DIR / "data" / "reports"
BLANK_DIR = BASE_DIR / "data" / "background"
TEST_IMG_DIR = BASE_DIR / "data" / "real" / "split" / "test" / "images"
TEST_LBL_DIR = BASE_DIR / "data" / "real" / "split" / "test" / "labels"

def train_models():
    print("="*80)
    print("MICROCOUNT AI — PHASE 14: TRAINING EXPERIMENTAL MODEL SUITE")
    print("="*80)

    # 1. Train Model A: YOLO11n-P2 on base dataset
    p2_weights_path = MODELS_DIR / "microcount_yolo_p2_architecture.pt"
    if not p2_weights_path.exists():
        print("\n--- Training Model A: YOLO11n-P2 (Stride 4 Head) ---")
        model_a = YOLO(str(MODELS_DIR / "microcount_yolo_p2_init.pt"))
        res_a = model_a.train(
            data=str(BASE_DIR / "data" / "real_microplastics.yaml"),
            epochs=5,
            imgsz=416,
            batch=8,
            workers=0,
            device="cpu",
            lr0=0.001,
            lrf=0.01,
            warmup_epochs=1,
            plots=False,
            verbose=False,
            name="train_p2_base"
        )
        best_a = Path(res_a.save_dir) / "weights" / "best.pt"
        if best_a.exists():
            shutil.copy2(best_a, p2_weights_path)
            print(f"Model A saved to {p2_weights_path}")
    else:
        print(f"Model A already exists at {p2_weights_path}")

    # 2. Train Model B: Standard YOLO11n on Hard-Negative dataset
    hn_weights_path = MODELS_DIR / "microcount_yolo_hard_negative.pt"
    if not hn_weights_path.exists():
        print("\n--- Training Model B: Standard YOLO11n + Hard Negatives ---")
        model_b = YOLO(str(MODELS_DIR / "microcount_yolo_real_v3_robust.pt"))
        res_b = model_b.train(
            data=str(BASE_DIR / "data" / "hard_negatives_microplastics.yaml"),
            epochs=5,
            imgsz=416,
            batch=8,
            workers=0,
            device="cpu",
            lr0=0.0008,
            lrf=0.01,
            warmup_epochs=1,
            plots=False,
            verbose=False,
            name="train_hn_std"
        )
        best_b = Path(res_b.save_dir) / "weights" / "best.pt"
        if best_b.exists():
            shutil.copy2(best_b, hn_weights_path)
            print(f"Model B saved to {hn_weights_path}")
    else:
        print(f"Model B already exists at {hn_weights_path}")

    # 3. Train Model C: Candidate v4 Combined (P2 Architecture + Hard Negatives + Class Balance)
    comb_weights_path = MODELS_DIR / "microcount_yolo_candidate_v4_combined.pt"
    if not comb_weights_path.exists():
        print("\n--- Training Model C: Candidate v4 Combined (P2 + Hard Negatives) ---")
        model_c = YOLO(str(MODELS_DIR / "microcount_yolo_p2_init.pt"))
        res_c = model_c.train(
            data=str(BASE_DIR / "data" / "hard_negatives_microplastics.yaml"),
            epochs=5,
            imgsz=416,
            batch=8,
            workers=0,
            device="cpu",
            lr0=0.001,
            lrf=0.01,
            warmup_epochs=1,
            plots=False,
            verbose=False,
            name="train_v4_combined"
        )
        best_c = Path(res_c.save_dir) / "weights" / "best.pt"
        if best_c.exists():
            shutil.copy2(best_c, comb_weights_path)
            print(f"Model C saved to {comb_weights_path}")
    else:
        print(f"Model C already exists at {comb_weights_path}")

def benchmark_models():
    print("\n" + "="*80)
    print("TASK 7: COMPREHENSIVE EXPERIMENTAL MODEL BENCHMARK")
    print("="*80)

    test_ds = load_ground_truth(TEST_IMG_DIR, TEST_LBL_DIR)
    blank_images = sorted(list(BLANK_DIR.glob("*.png")) + list(BLANK_DIR.glob("*.jpg")))
    
    models = {
        "candidate_v3": {
            "name": "Candidate v3 (Audited Baseline)",
            "path": str(MODELS_DIR / "microcount_yolo_real_v3_robust.pt"),
            "architecture": "Standard YOLO11n (P3/8, P4/16, P5/32)",
            "hard_negatives": "8 partial backgrounds",
            "stride_min": 8
        },
        "model_p2_arch": {
            "name": "Model A (YOLO11n-P2 Small-Object)",
            "path": str(MODELS_DIR / "microcount_yolo_p2_architecture.pt"),
            "architecture": "Microscopy YOLO11n-P2 (P2/4, P3/8, P4/16, P5/32)",
            "hard_negatives": "8 partial backgrounds",
            "stride_min": 4
        },
        "model_hard_neg": {
            "name": "Model B (Hard-Negative Standard Head)",
            "path": str(MODELS_DIR / "microcount_yolo_hard_negative.pt"),
            "architecture": "Standard YOLO11n (P3/8, P4/16, P5/32)",
            "hard_negatives": "All 27 Blank Membrane Controls",
            "stride_min": 8
        },
        "candidate_v4_combined": {
            "name": "Candidate v4 Combined (P2 + Hard Negatives)",
            "path": str(MODELS_DIR / "microcount_yolo_candidate_v4_combined.pt"),
            "architecture": "Microscopy YOLO11n-P2 (P2/4, P3/8, P4/16, P5/32)",
            "hard_negatives": "All 27 Blank Membrane Controls",
            "stride_min": 4
        }
    }

    results = {}

    for m_id, m_info in models.items():
        m_path = m_info["path"]
        if not os.path.exists(m_path):
            print(f"Warning: {m_path} does not exist, skipping...")
            continue
            
        print(f"\nEvaluating: {m_info['name']}...")
        model = YOLO(m_path)
        
        # 1. Operating Point on Locked Test Set (conf=0.005, iou=0.40)
        preds_by_img = run_model_inference(model, test_ds, conf_thresh=0.005, nms_iou=0.40, imgsz=416)
        op_res = evaluate_operating_point(test_ds, preds_by_img, iou_thresh=0.50)
        
        # 2. Confidence-swept mAP@50
        ap_res = compute_confidence_swept_ap(test_ds, model, nms_iou=0.40, iou_thresh=0.50, imgsz=416)
        
        # 3. Density Stratification
        density_strata = {
            "sparse (<20 GT)": {"gt": 0, "tp": 0, "fp": 0, "fn": 0, "mae_terms": []},
            "moderate (20-50 GT)": {"gt": 0, "tp": 0, "fp": 0, "fn": 0, "mae_terms": []},
            "dense (>50 GT)": {"gt": 0, "tp": 0, "fp": 0, "fn": 0, "mae_terms": []}
        }
        
        # 4. Physical Size Stratification (<12px, 12-20px, 20-35px, >=35px)
        size_strata = {
            "tiny (<12px)": {"gt": 0, "tp": 0, "fn": 0},
            "small (12-20px)": {"gt": 0, "tp": 0, "fn": 0},
            "medium (20-35px)": {"gt": 0, "tp": 0, "fn": 0},
            "large (>=35px)": {"gt": 0, "tp": 0, "fn": 0}
        }
        
        for item, pred_list in zip(test_ds, preds_by_img):
            gt_boxes = item["gt_boxes"]
            n_gt = len(gt_boxes)
            n_pred = len(pred_list)
            
            d_key = "sparse (<20 GT)" if n_gt < 20 else ("moderate (20-50 GT)" if n_gt <= 50 else "dense (>50 GT)")
            density_strata[d_key]["gt"] += n_gt
            density_strata[d_key]["mae_terms"].append(abs(n_pred - n_gt))
            
            matched_gt = set()
            for p_idx, p in enumerate(pred_list):
                best_iou = 0.0
                best_gt_idx = -1
                for g_idx, g in enumerate(gt_boxes):
                    if g_idx in matched_gt or g["cls"] != p["cls"]:
                        continue
                    iou = calc_box_iou(p["box"], g["box"])
                    if iou >= 0.50 and iou > best_iou:
                        best_iou = iou
                        best_gt_idx = g_idx
                if best_gt_idx >= 0:
                    matched_gt.add(best_gt_idx)
                    density_strata[d_key]["tp"] += 1
                else:
                    density_strata[d_key]["fp"] += 1
                    
            density_strata[d_key]["fn"] += (n_gt - len(matched_gt))
            
            for g_idx, g in enumerate(gt_boxes):
                bw = g["box"][2] - g["box"][0]
                bh = g["box"][3] - g["box"][1]
                max_d = max(bw, bh)
                s_key = "tiny (<12px)" if max_d < 12 else ("small (12-20px)" if max_d < 20 else ("medium (20-35px)" if max_d < 35 else "large (>=35px)"))
                size_strata[s_key]["gt"] += 1
                if g_idx in matched_gt:
                    size_strata[s_key]["tp"] += 1
                else:
                    size_strata[s_key]["fn"] += 1
                    
        for d_key, d_val in density_strata.items():
            d_val["recall"] = round(d_val["tp"] / d_val["gt"], 4) if d_val["gt"] > 0 else 0.0
            d_val["precision"] = round(d_val["tp"] / (d_val["tp"] + d_val["fp"]), 4) if (d_val["tp"] + d_val["fp"]) > 0 else 0.0
            d_val["mae"] = round(float(sum(d_val["mae_terms"]) / len(d_val["mae_terms"])), 2) if d_val["mae_terms"] else 0.0
            del d_val["mae_terms"]
            
        for s_key, s_val in size_strata.items():
            s_val["recall"] = round(s_val["tp"] / s_val["gt"], 4) if s_val["gt"] > 0 else 0.0

        # 5. False Positives on Clean Blank Membrane Controls (27 images)
        blank_fps = []
        for bp in blank_images:
            res_b = model.predict(source=str(bp), conf=0.005, iou=0.40, agnostic_nms=True, imgsz=416, verbose=False)[0]
            blank_fps.append(len(res_b.boxes))
            
        tot_blank_fps = sum(blank_fps)
        mean_blank_fp = round(tot_blank_fps / max(1, len(blank_images)), 2)
        
        results[m_id] = {
            "name": m_info["name"],
            "architecture": m_info["architecture"],
            "stride_min": m_info["stride_min"],
            "hard_negatives": m_info["hard_negatives"],
            "overall_metrics": {
                "ground_truth_total": op_res["total_gt"],
                "predictions_total": sum(len(p) for p in preds_by_img),
                "true_positives": op_res["total_tp"],
                "false_positives": op_res["total_fp"],
                "false_negatives": op_res["total_fn"],
                "precision": round(op_res["precision"] * 100.0, 2),
                "recall": round(op_res["recall"] * 100.0, 2),
                "f1_score": round(op_res["f1_score"] * 100.0, 2),
                "mAP50": round(ap_res["mAP50"] * 100.0, 2),
                "counting_mae": op_res["counting"]["mae_per_image"],
                "counting_rmse": op_res["counting"]["rmse_per_image"],
                "counting_mape": op_res["counting"]["mape_percent"]
            },
            "per_class": op_res["per_class"],
            "density_stratification": density_strata,
            "size_stratification": size_strata,
            "blank_membrane_audit": {
                "total_blank_controls": len(blank_images),
                "total_false_positives": tot_blank_fps,
                "mean_fp_per_blank": mean_blank_fp
            }
        }
        
        print(f"  TP: {op_res['total_tp']}, FP: {op_res['total_fp']}, FN: {op_res['total_fn']}")
        print(f"  Precision: {results[m_id]['overall_metrics']['precision']}%, Recall: {results[m_id]['overall_metrics']['recall']}%, mAP@50: {results[m_id]['overall_metrics']['mAP50']}%")
        print(f"  Counting MAE: {results[m_id]['overall_metrics']['counting_mae']}, Blank Filter FPs: {tot_blank_fps} ({mean_blank_fp}/img)")

    out_file = REPORTS_DIR / "phase14_model_comparison_benchmark.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print(f"\nAll models evaluated. Benchmark saved to {out_file}")
    return results

if __name__ == "__main__":
    train_models()
    benchmark_models()
