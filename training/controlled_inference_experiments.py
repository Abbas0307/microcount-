"""
MicroCount AI — Phase 12: Controlled Inference Experiments Matrix
Compares:
1. Full-Image 416x416 Baseline
2. Full-Image 640x640 Higher-Resolution
3. 2x2 Tiled Inference (WBF, 20% overlap, 416 tiles)
4. 3x3 Tiled Inference (WBF, 20% overlap, 416 tiles)
5. Best-Tuned Tiled Configuration (Validation-selected)
6. Classical Distance-Transform Watershed Segmentation
Evaluates full detection, counting (MAE, RMSE, MAPE, Signed Bias), latency, memory,
and strata breakdown (Sparse, Moderate, Dense) on the locked test set.
"""

from pathlib import Path
import json
import time
import os
import sys
import psutil
import numpy as np
import cv2
from ultralytics import YOLO

sys.path.append(os.path.abspath("training"))
from standard_metrics_engine import (
    load_ground_truth,
    calc_box_iou,
    compute_counting_metrics,
    CLASSES
)
from tiled_inference_engine import run_tiled_inference
from segmentation_particle_counter import run_watershed_segmentation

BASE_DIR = Path(__file__).resolve().parent.parent
VAL_IMG_DIR = BASE_DIR / "data" / "real" / "split" / "val" / "images"
VAL_LBL_DIR = BASE_DIR / "data" / "real" / "split" / "val" / "labels"
TEST_IMG_DIR = BASE_DIR / "data" / "real" / "split" / "test" / "images"
TEST_LBL_DIR = BASE_DIR / "data" / "real" / "split" / "test" / "labels"
OUTPUT_REPORT = BASE_DIR / "data" / "reports" / "phase12_controlled_experiments.json"

def evaluate_predictions_on_dataset(dataset, predictions_by_img, iou_thresh=0.50):
    tot_gt = sum(len(x["gt_boxes"]) for x in dataset)
    tot_pred = sum(len(p) for p in predictions_by_img)
    
    tot_tp = 0
    tot_fp = 0
    per_image_counts = []
    
    # Class-level counters for mAP computation
    class_eval = {c: {"scores": [], "matches": [], "total_gt": 0} for c in range(len(CLASSES))}
    for item in dataset:
        for g in item["gt_boxes"]:
            class_eval[g["cls"]]["total_gt"] += 1
            
    for item, preds in zip(dataset, predictions_by_img):
        gt_boxes = item["gt_boxes"]
        n_gt = len(gt_boxes)
        n_pred = len(preds)
        
        matched_gt = set()
        img_tp = 0
        img_fp = 0
        
        # Sort preds by conf desc
        sorted_preds = sorted(preds, key=lambda x: x["conf"], reverse=True)
        for p in sorted_preds:
            c = p["cls"]
            score = p["conf"]
            best_iou = 0.0
            best_g_idx = -1
            for g_idx, g in enumerate(gt_boxes):
                if g_idx not in matched_gt and g["cls"] == c:
                    iou = calc_box_iou(p["box"], g["box"])
                    if iou > best_iou:
                        best_iou = iou
                        best_g_idx = g_idx
                        
            if best_iou >= iou_thresh:
                matched_gt.add(best_g_idx)
                img_tp += 1
                class_eval[c]["matches"].append(1)
            else:
                img_fp += 1
                class_eval[c]["matches"].append(0)
            class_eval[c]["scores"].append(score)
            
        tot_tp += img_tp
        tot_fp += img_fp
        
        per_image_counts.append({
            "image": Path(item["image_path"]).name,
            "ground_truth_count": n_gt,
            "predicted_count": n_pred,
            "signed_error": n_pred - n_gt,
            "absolute_error": abs(n_pred - n_gt)
        })
        
    tot_fn = tot_gt - tot_tp
    prec = tot_tp / max(1, tot_pred)
    rec = tot_tp / max(1, tot_gt)
    f1 = 2 * (prec * rec) / (prec + rec) if (prec + rec) > 0 else 0.0
    
    # Counting metrics
    counting = compute_counting_metrics(per_image_counts)
    
    # Simplified discrete mAP50 approximation
    ap_sum = 0.0
    classes_eval_count = 0
    for c in range(len(CLASSES)):
        n_c_gt = class_eval[c]["total_gt"]
        if n_c_gt == 0:
            continue
        classes_eval_count += 1
        matches = np.array(class_eval[c]["matches"])
        scores = np.array(class_eval[c]["scores"])
        if len(matches) == 0:
            continue
        sort_inds = np.argsort(-scores)
        matches_sorted = matches[sort_inds]
        cum_tp = np.cumsum(matches_sorted)
        cum_fp = np.cumsum(1 - matches_sorted)
        precisions = cum_tp / (cum_tp + cum_fp)
        recalls = cum_tp / n_c_gt
        # 11-point interpolation
        ap = 0.0
        for t in np.linspace(0, 1, 11):
            p_above = precisions[recalls >= t]
            ap += (np.max(p_above) if len(p_above) > 0 else 0.0) / 11.0
        ap_sum += ap
    map50 = ap_sum / max(1, classes_eval_count)
    
    return {
        "ground_truth": tot_gt,
        "predictions": tot_pred,
        "tp": tot_tp,
        "fp": tot_fp,
        "fn": tot_fn,
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "f1_score": round(f1, 4),
        "map50": round(map50, 4),
        "mae": round(counting["mae_per_image"], 2),
        "rmse": round(counting["rmse_per_image"], 2),
        "mape": round(counting["mape_percent"], 2),
        "mean_signed_count_error": round(counting["mean_signed_count_error"], 2),
        "per_image": per_image_counts
    }

def run_controlled_matrix():
    print("=" * 80)
    print("TASK 7: CONTROLLED EXPERIMENT MATRIX")
    print("=" * 80)

    val_ds = load_ground_truth(VAL_IMG_DIR, VAL_LBL_DIR)
    test_ds = load_ground_truth(TEST_IMG_DIR, TEST_LBL_DIR)
    
    v3_path = BASE_DIR / "models" / "microcount_yolo_real_v3_robust.pt"
    model = YOLO(str(v3_path))
    
    # 1. Validation Tuning Sweep (Select optimal tile config)
    print("\n--- Tuning Tiled Configurations on Validation Set ---")
    val_configs = [
        {"name": "2x2_wbf_ov15", "grid_n": 2, "overlap": 0.15, "merge": "wbf", "iou": 0.45},
        {"name": "2x2_wbf_ov20", "grid_n": 2, "overlap": 0.20, "merge": "wbf", "iou": 0.45},
        {"name": "2x2_wbf_ov25", "grid_n": 2, "overlap": 0.25, "merge": "wbf", "iou": 0.45},
        {"name": "2x2_nms_ov20", "grid_n": 2, "overlap": 0.20, "merge": "class_agnostic_nms", "iou": 0.45},
        {"name": "3x3_wbf_ov20", "grid_n": 3, "overlap": 0.20, "merge": "wbf", "iou": 0.45}
    ]
    
    best_val_cfg = None
    best_val_f1 = -1.0
    
    for cfg in val_configs:
        preds = []
        for item in val_ds:
            res = run_tiled_inference(
                model, item["image_path"],
                grid_n=cfg["grid_n"], overlap=cfg["overlap"],
                merge_method=cfg["merge"], merge_iou=cfg["iou"]
            )
            preds.append(res["predictions"])
        val_eval = evaluate_predictions_on_dataset(val_ds, preds)
        print(f"Val Config: {cfg['name']:15s} -> Prec: {val_eval['precision']*100:5.2f}%, Rec: {val_eval['recall']*100:5.2f}%, F1: {val_eval['f1_score']:.4f}, MAE: {val_eval['mae']:4.1f}")
        if val_eval["f1_score"] > best_val_f1:
            best_val_f1 = val_eval["f1_score"]
            best_val_cfg = cfg
            
    print(f"\nOptimal Validation Configuration Selected: {best_val_cfg['name']} (F1: {best_val_f1:.4f})")

    # 2. Benchmark All Configurations on Locked Test Set
    test_experiments = [
        {"id": "exp1_full_416", "name": "1. Full-Image 416x416 Baseline", "type": "full", "imgsz": 416},
        {"id": "exp2_full_640", "name": "2. Full-Image 640x640 Higher-Res", "type": "full", "imgsz": 640},
        {"id": "exp3_tiled_2x2", "name": "3. 2x2 Tiled Inference (WBF, 20% ov)", "type": "tiled", "grid_n": 2, "overlap": 0.20, "merge": "wbf", "iou": 0.45},
        {"id": "exp4_tiled_3x3", "name": "4. 3x3 Tiled Inference (WBF, 20% ov)", "type": "tiled", "grid_n": 3, "overlap": 0.20, "merge": "wbf", "iou": 0.45},
        {"id": "exp5_best_val_tiled", "name": f"5. Best Validation Tiled ({best_val_cfg['name']})", "type": "tiled", **best_val_cfg},
        {"id": "exp6_watershed", "name": "6. Classical Distance-Transform Watershed", "type": "segmentation"}
    ]

    # Pre-define density strata on test set
    # Sparse: <= 25, Moderate: 26-60, Dense: > 60
    strata_indices = {
        "sparse": [i for i, x in enumerate(test_ds) if len(x["gt_boxes"]) <= 25],
        "moderate": [i for i, x in enumerate(test_ds) if 26 <= len(x["gt_boxes"]) <= 60],
        "dense": [i for i, x in enumerate(test_ds) if len(x["gt_boxes"]) > 60]
    }
    
    experiment_results = []
    
    print("\n" + "=" * 80)
    print("RUNNING LOCKED TEST SET BENCHMARKS")
    print("=" * 80)

    process = psutil.Process()
    
    for exp in test_experiments:
        print(f"\nExecuting: {exp['name']}...")
        preds_all = []
        latencies = []
        
        mem_before = process.memory_info().rss / (1024 * 1024)
        t_start = time.perf_counter()
        
        for item in test_ds:
            t0 = time.perf_counter()
            if exp["type"] == "full":
                res = model.predict(
                    source=item["image_path"],
                    conf=0.005,
                    iou=0.40,
                    agnostic_nms=True,
                    imgsz=exp["imgsz"],
                    verbose=False
                )[0]
                preds = []
                for b in res.boxes:
                    preds.append({
                        "box": b.xyxy[0].tolist(),
                        "conf": float(b.conf[0]),
                        "cls": int(b.cls[0]),
                        "class_name": CLASSES[int(b.cls[0])]
                    })
                preds_all.append(preds)
            elif exp["type"] == "tiled":
                res = run_tiled_inference(
                    model, item["image_path"],
                    grid_n=exp["grid_n"], overlap=exp["overlap"],
                    merge_method=exp.get("merge", "wbf"), merge_iou=exp.get("iou", 0.45)
                )
                preds_all.append(res["predictions"])
            elif exp["type"] == "segmentation":
                img = cv2.imread(item["image_path"])
                res = run_watershed_segmentation(img)
                preds_all.append(res["particles"])
                
            latencies.append((time.perf_counter() - t0) * 1000.0) # ms
            
        total_time = time.perf_counter() - t_start
        mem_after = process.memory_info().rss / (1024 * 1024)
        avg_latency = float(np.mean(latencies))
        
        # Overall evaluation
        overall_eval = evaluate_predictions_on_dataset(test_ds, preds_all)
        
        # Density-stratified evaluation
        strata_eval = {}
        for s_name, indices in strata_indices.items():
            sub_ds = [test_ds[i] for i in indices]
            sub_preds = [preds_all[i] for i in indices]
            strata_eval[s_name] = evaluate_predictions_on_dataset(sub_ds, sub_preds)
            
        res_record = {
            "experiment_id": exp["id"],
            "name": exp["name"],
            "type": exp["type"],
            "avg_latency_ms": round(avg_latency, 2),
            "peak_memory_mb": round(mem_after, 2),
            "overall_metrics": {
                "tp": overall_eval["tp"],
                "fp": overall_eval["fp"],
                "fn": overall_eval["fn"],
                "precision": overall_eval["precision"],
                "recall": overall_eval["recall"],
                "f1_score": overall_eval["f1_score"],
                "map50": overall_eval["map50"],
                "mae": overall_eval["mae"],
                "rmse": overall_eval["rmse"],
                "mape": overall_eval["mape"],
                "mean_signed_count_error": overall_eval["mean_signed_count_error"]
            },
            "density_stratified": {
                "sparse": {
                    "tp": strata_eval["sparse"]["tp"],
                    "fp": strata_eval["sparse"]["fp"],
                    "fn": strata_eval["sparse"]["fn"],
                    "recall": strata_eval["sparse"]["recall"],
                    "precision": strata_eval["sparse"]["precision"],
                    "mae": strata_eval["sparse"]["mae"]
                },
                "moderate": {
                    "tp": strata_eval["moderate"]["tp"],
                    "fp": strata_eval["moderate"]["fp"],
                    "fn": strata_eval["moderate"]["fn"],
                    "recall": strata_eval["moderate"]["recall"],
                    "precision": strata_eval["moderate"]["precision"],
                    "mae": strata_eval["moderate"]["mae"]
                },
                "dense": {
                    "tp": strata_eval["dense"]["tp"],
                    "fp": strata_eval["dense"]["fp"],
                    "fn": strata_eval["dense"]["fn"],
                    "recall": strata_eval["dense"]["recall"],
                    "precision": strata_eval["dense"]["precision"],
                    "mae": strata_eval["dense"]["mae"]
                }
            }
        }
        experiment_results.append(res_record)
        
        print(f"  Overall -> Prec: {overall_eval['precision']*100:5.2f}%, Rec: {overall_eval['recall']*100:5.2f}%, F1: {overall_eval['f1_score']:.4f}, mAP50: {overall_eval['map50']*100:5.2f}%, MAE: {overall_eval['mae']:4.1f}, Latency: {avg_latency:.1f}ms")
        print(f"  Strata Recalls -> Sparse: {strata_eval['sparse']['recall']*100:5.2f}%, Mod: {strata_eval['moderate']['recall']*100:5.2f}%, Dense: {strata_eval['dense']['recall']*100:5.2f}%")
        print(f"  Strata MAE     -> Sparse: {strata_eval['sparse']['mae']:4.1f}, Mod: {strata_eval['moderate']['mae']:4.1f}, Dense: {strata_eval['dense']['mae']:4.1f}")

    final_report = {
        "task": "TASK 7: Controlled Experiment Matrix",
        "benchmark_dataset": "Historical Locked Test Set (14 PS images, 655 GT particles)",
        "model_checkpoint": "microcount_yolo_real_v3_robust.pt",
        "validation_selected_config": best_val_cfg,
        "experiments": experiment_results
    }

    with open(OUTPUT_REPORT, "w") as f:
        json.dump(final_report, f, indent=2)

    print("\nControlled Experiment Matrix complete. Report written to:", OUTPUT_REPORT)
    return final_report

if __name__ == "__main__":
    run_controlled_matrix()
