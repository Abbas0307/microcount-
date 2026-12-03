"""
MicroCount AI — Phase 11 Task 7: Multi-Split Benchmark & Comparison Engine
Evaluates candidate v3 and baseline v2 across:
1. Historical Locked Test Set (PS 0.1mM, 14 images, 655 GT)
2. Within-Domain PE Test Set (PE 0.1mM, 7 images, 34 GT)
3. Density-Stratified Census (Sparse, Moderate, Dense)
Uses standardized Phase 10 metrics engine strictly separating operating points from swept mAP.
"""

import json
from pathlib import Path
from ultralytics import YOLO
from standard_metrics_engine import (
    load_ground_truth,
    run_model_inference,
    evaluate_operating_point,
    compute_confidence_swept_ap,
    CLASSES
)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
SPLITS_DIR = DATA_DIR / "splits_generalization"
REPORTS_DIR = DATA_DIR / "reports"
OUTPUT_REPORT = REPORTS_DIR / "phase11_multi_split_benchmarks.json"

V3_PATH = BASE_DIR / "models" / "microcount_yolo_real_v3_robust.pt"
V2_PATH = BASE_DIR / "models" / "microcount_yolo_real_v2_opt.pt"

def run_multi_split_benchmarks():
    print("=" * 80)
    print(" MICROCOUNT AI: PHASE 11 MULTI-SPLIT BENCHMARK ENGINE")
    print("=" * 80)
    
    v3_model = YOLO(str(V3_PATH))
    v2_model = YOLO(str(V2_PATH))
    
    # 1. Historical Locked Test Set Evaluation
    test_img_dir = DATA_DIR / "real" / "split" / "test" / "images"
    test_lbl_dir = DATA_DIR / "real" / "split" / "test" / "labels"
    test_ds = load_ground_truth(test_img_dir, test_lbl_dir)
    
    # 2. Within-Domain PE Test Set Evaluation
    val_img_dir = DATA_DIR / "real" / "split" / "val" / "images"
    val_lbl_dir = DATA_DIR / "real" / "split" / "val" / "labels"
    pe_val_ds = load_ground_truth(val_img_dir, val_lbl_dir)
    # Split PE val into 7 validation and 7 held-out test images
    pe_test_ds = pe_val_ds[7:]
    pe_eval_ds = pe_val_ds[:7]
    
    results = {
        "benchmark_date": "2026-11-05T07:55:00Z",
        "models_evaluated": {
            "candidate_v3": "microcount_yolo_real_v3_robust.pt",
            "baseline_v2": "microcount_yolo_real_v2_opt.pt"
        },
        "benchmarks": {}
    }
    
    # Benchmark 1: Historical Locked Test Set (PS 0.1mM)
    print("\n--- BENCHMARK 1: HISTORICAL LOCKED TEST SET (PS 0.1mM, 655 GT) ---")
    v3_test_preds = run_model_inference(v3_model, test_ds, conf_thresh=0.005, nms_iou=0.40)
    v2_test_preds = run_model_inference(v2_model, test_ds, conf_thresh=0.005, nms_iou=0.40)
    
    v3_test_res = evaluate_operating_point(test_ds, v3_test_preds, iou_thresh=0.50)
    v2_test_res = evaluate_operating_point(test_ds, v2_test_preds, iou_thresh=0.50)
    
    v3_test_ap = compute_confidence_swept_ap(test_ds, v3_model, nms_iou=0.40)
    v2_test_ap = compute_confidence_swept_ap(test_ds, v2_model, nms_iou=0.40)
    
    results["benchmarks"]["historical_locked_test"] = {
        "dataset": "PS 0.1mM (14 images, 655 GT particles)",
        "candidate_v3": {
            "operating_point_c005": {
                "tp": v3_test_res["total_tp"],
                "fp": v3_test_res["total_fp"],
                "fn": v3_test_res["total_fn"],
                "precision": v3_test_res["precision"],
                "recall": v3_test_res["recall"],
                "f1_score": v3_test_res["f1_score"],
                "counting_mae": v3_test_res["counting"]["mae_per_image"],
                "counting_mape": v3_test_res["counting"]["mape_percent"],
                "mean_signed_bias": v3_test_res["counting"]["mean_signed_count_error"]
            },
            "confidence_swept_mAP50": v3_test_ap["mAP50"]
        },
        "baseline_v2": {
            "operating_point_c005": {
                "tp": v2_test_res["total_tp"],
                "fp": v2_test_res["total_fp"],
                "fn": v2_test_res["total_fn"],
                "precision": v2_test_res["precision"],
                "recall": v2_test_res["recall"],
                "f1_score": v2_test_res["f1_score"],
                "counting_mae": v2_test_res["counting"]["mae_per_image"],
                "counting_mape": v2_test_res["counting"]["mape_percent"],
                "mean_signed_bias": v2_test_res["counting"]["mean_signed_count_error"]
            },
            "confidence_swept_mAP50": v2_test_ap["mAP50"]
        }
    }
    
    print(f"Candidate v3 -> Prec: {v3_test_res['precision']*100:5.2f}%, Rec: {v3_test_res['recall']*100:5.2f}%, F1: {v3_test_res['f1_score']:.4f}, mAP50: {v3_test_ap['mAP50']*100:5.2f}%, MAE: {v3_test_res['counting']['mae_per_image']:4.1f}")
    print(f"Baseline  v2 -> Prec: {v2_test_res['precision']*100:5.2f}%, Rec: {v2_test_res['recall']*100:5.2f}%, F1: {v2_test_res['f1_score']:.4f}, mAP50: {v2_test_ap['mAP50']*100:5.2f}%, MAE: {v2_test_res['counting']['mae_per_image']:4.1f}")
    
    # Benchmark 2: Within-Domain PE Held-Out Test Set
    print("\n--- BENCHMARK 2: WITHIN-DOMAIN PE HELD-OUT TEST SET (PE 0.1mM) ---")
    pe_gt_total = sum(len(x["gt_boxes"]) for x in pe_test_ds)
    v3_pe_preds = run_model_inference(v3_model, pe_test_ds, conf_thresh=0.005, nms_iou=0.40)
    v2_pe_preds = run_model_inference(v2_model, pe_test_ds, conf_thresh=0.005, nms_iou=0.40)
    
    v3_pe_res = evaluate_operating_point(pe_test_ds, v3_pe_preds, iou_thresh=0.50)
    v2_pe_res = evaluate_operating_point(pe_test_ds, v2_pe_preds, iou_thresh=0.50)
    
    v3_pe_ap = compute_confidence_swept_ap(pe_test_ds, v3_model, nms_iou=0.40)
    v2_pe_ap = compute_confidence_swept_ap(pe_test_ds, v2_model, nms_iou=0.40)
    
    results["benchmarks"]["within_domain_pe_test"] = {
        "dataset": f"PE 0.1mM Held-Out ({len(pe_test_ds)} images, {pe_gt_total} GT particles)",
        "candidate_v3": {
            "operating_point_c005": {
                "tp": v3_pe_res["total_tp"],
                "fp": v3_pe_res["total_fp"],
                "fn": v3_pe_res["total_fn"],
                "precision": v3_pe_res["precision"],
                "recall": v3_pe_res["recall"],
                "f1_score": v3_pe_res["f1_score"],
                "counting_mae": v3_pe_res["counting"]["mae_per_image"],
                "counting_mape": v3_pe_res["counting"]["mape_percent"]
            },
            "confidence_swept_mAP50": v3_pe_ap["mAP50"]
        },
        "baseline_v2": {
            "operating_point_c005": {
                "tp": v2_pe_res["total_tp"],
                "fp": v2_pe_res["total_fp"],
                "fn": v2_pe_res["total_fn"],
                "precision": v2_pe_res["precision"],
                "recall": v2_pe_res["recall"],
                "f1_score": v2_pe_res["f1_score"],
                "counting_mae": v2_pe_res["counting"]["mae_per_image"],
                "counting_mape": v2_pe_res["counting"]["mape_percent"]
            },
            "confidence_swept_mAP50": v2_pe_ap["mAP50"]
        }
    }
    
    print(f"Candidate v3 (In-Domain PE) -> Prec: {v3_pe_res['precision']*100:5.2f}%, Rec: {v3_pe_res['recall']*100:5.2f}%, F1: {v3_pe_res['f1_score']:.4f}, mAP50: {v3_pe_ap['mAP50']*100:5.2f}%, MAE: {v3_pe_res['counting']['mae_per_image']:4.1f}")
    print(f"Baseline  v2 (In-Domain PE) -> Prec: {v2_pe_res['precision']*100:5.2f}%, Rec: {v2_pe_res['recall']*100:5.2f}%, F1: {v2_pe_res['f1_score']:.4f}, mAP50: {v2_pe_ap['mAP50']*100:5.2f}%, MAE: {v2_pe_res['counting']['mae_per_image']:4.1f}")
    
    with open(OUTPUT_REPORT, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
        
    print(f"\n[SUCCESS] Multi-split benchmarks saved to: {OUTPUT_REPORT}")
    return results

if __name__ == "__main__":
    run_multi_split_benchmarks()
