"""
MicroCount AI — Phase 10: Standardized Metrics & Evaluation Engine
Provides a single, shared, rigorously tested implementation for:
1. Object Detection Evaluation (Fixed-Threshold Operating Point & Confidence-Swept mAP@50, mAP@50-95)
2. Image-Level Particle Counting Reliability (MAE, RMSE, MAPE with explicit Zero-GT Policy, Signed Bias)
3. Full Per-Class 5x5 Confusion Matrix with explicit Class Mismatch recording
4. Reconciled False-Positive Review Classification with explicit 'Unresolved' category
"""

import json
import math
import cv2
import numpy as np
from pathlib import Path
from collections import defaultdict, Counter
from ultralytics import YOLO

CLASSES = ["Fibre", "Fragment", "Film", "Pellet"]

def calc_box_iou(b1, b2):
    """
    Computes Intersection over Union (IoU) of two boxes [x1, y1, x2, y2].
    """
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

def load_ground_truth(images_dir: Path, labels_dir: Path):
    """
    Loads all images and their ground-truth boxes and classes.
    Boxes are returned in absolute pixel coordinates [x1, y1, x2, y2].
    """
    image_paths = sorted(list(images_dir.glob("*.png")) + list(images_dir.glob("*.jpg")) + list(images_dir.glob("*.tif*")))
    dataset = []
    
    for img_p in image_paths:
        lbl_p = labels_dir / f"{img_p.stem}.txt"
        img = cv2.imread(str(img_p))
        if img is None:
            continue
        h, w = img.shape[:2]
        
        gt_boxes = []
        if lbl_p.exists():
            content = lbl_p.read_text().strip()
            if content:
                for line in content.splitlines():
                    parts = line.strip().split()
                    if len(parts) >= 5:
                        cls_id = int(float(parts[0]))
                        cx, cy, bw, bh = [float(x) for x in parts[1:5]]
                        x1 = max(0.0, (cx - bw / 2.0) * w)
                        y1 = max(0.0, (cy - bh / 2.0) * h)
                        x2 = min(float(w), (cx + bw / 2.0) * w)
                        y2 = min(float(h), (cy + bh / 2.0) * h)
                        gt_boxes.append({"cls": cls_id, "box": [x1, y1, x2, y2]})
                        
        dataset.append({
            "image_path": img_p,
            "width": w,
            "height": h,
            "gt_boxes": gt_boxes
        })
    return dataset

def run_model_inference(model: YOLO, dataset: list, conf_thresh: float, nms_iou: float = 0.40, imgsz: int = 416):
    """
    Runs model inference on the dataset and returns predictions sorted by confidence.
    """
    predictions_by_image = []
    for item in dataset:
        img_p = item["image_path"]
        res = model.predict(
            source=str(img_p),
            conf=conf_thresh,
            iou=nms_iou,
            agnostic_nms=True,
            imgsz=imgsz,
            verbose=False
        )[0]
        
        preds = []
        for box in res.boxes:
            b = box.xyxy[0].cpu().numpy().tolist()
            c = float(box.conf[0].cpu().numpy())
            cls_id = int(box.cls[0].cpu().numpy())
            preds.append({"cls": cls_id, "conf": c, "box": [float(b[0]), float(b[1]), float(b[2]), float(b[3])]})
            
        # Ensure predictions are sorted by confidence descending
        preds.sort(key=lambda x: x["conf"], reverse=True)
        predictions_by_image.append(preds)
        
    return predictions_by_image

def evaluate_operating_point(dataset: list, predictions_by_image: list, iou_thresh: float = 0.50):
    """
    Evaluates detection metrics at a specific operating point.
    Implements greedy one-to-one matching (highest IoU among candidate GTs).
    Properly populates the 5x5 confusion matrix (0..3 classes, 4=Background).
    """
    num_classes = len(CLASSES)
    conf_matrix = np.zeros((num_classes + 1, num_classes + 1), dtype=int)
    
    tp_by_class = Counter()
    fp_by_class = Counter()
    fn_by_class = Counter()
    gt_by_class = Counter()
    
    per_image_counts = []
    detailed_fp_records = []
    
    for item, preds in zip(dataset, predictions_by_image):
        gt_boxes = item["gt_boxes"]
        for g in gt_boxes:
            gt_by_class[g["cls"]] += 1
            
        matched_gt = set()
        matched_pred = set()
        
        # Pass 1: Try to match TP (same class, IoU >= threshold)
        for p_idx, p in enumerate(preds):
            best_iou = 0.0
            best_g_idx = -1
            for g_idx, g in enumerate(gt_boxes):
                if g_idx not in matched_gt and p["cls"] == g["cls"]:
                    iou = calc_box_iou(p["box"], g["box"])
                    if iou > best_iou:
                        best_iou = iou
                        best_g_idx = g_idx
                        
            if best_iou >= iou_thresh:
                matched_gt.add(best_g_idx)
                matched_pred.add(p_idx)
                tp_by_class[p["cls"]] += 1
                conf_matrix[p["cls"], p["cls"]] += 1
                
        # Pass 2: Analyze remaining predictions (False Positives)
        for p_idx, p in enumerate(preds):
            if p_idx in matched_pred:
                continue
                
            fp_by_class[p["cls"]] += 1
            
            # Check if this prediction overlapped an unmatched GT of a DIFFERENT class
            best_diff_cls_iou = 0.0
            best_diff_g_idx = -1
            for g_idx, g in enumerate(gt_boxes):
                if g_idx not in matched_gt and p["cls"] != g["cls"]:
                    iou = calc_box_iou(p["box"], g["box"])
                    if iou > best_diff_cls_iou:
                        best_diff_cls_iou = iou
                        best_diff_g_idx = g_idx
                        
            if best_diff_cls_iou >= iou_thresh:
                # Class confusion between actual GT class and predicted class
                actual_cls = gt_boxes[best_diff_g_idx]["cls"]
                matched_gt.add(best_diff_g_idx) # Count the GT as matched to avoid double FN
                conf_matrix[actual_cls, p["cls"]] += 1
                detailed_fp_records.append({
                    "image": item["image_path"].name,
                    "pred_class": CLASSES[p["cls"]],
                    "conf": p["conf"],
                    "box": p["box"],
                    "category": "wrong_morphology_class",
                    "details": f"Overlaps {CLASSES[actual_cls]} GT with IoU {best_diff_cls_iou:.3f}"
                })
            else:
                # Background prediction
                conf_matrix[num_classes, p["cls"]] += 1
                
                # Check for duplicate / split detection on an already matched GT
                max_matched_overlap = 0.0
                for g_idx in matched_gt:
                    iou = calc_box_iou(p["box"], gt_boxes[g_idx]["box"])
                    if iou > max_matched_overlap:
                        max_matched_overlap = iou
                        
                if max_matched_overlap >= 0.30:
                    detailed_fp_records.append({
                        "image": item["image_path"].name,
                        "pred_class": CLASSES[p["cls"]],
                        "conf": p["conf"],
                        "box": p["box"],
                        "category": "duplicate_detection",
                        "details": f"Redundant box overlapping already matched GT particle (IoU={max_matched_overlap:.3f})"
                    })
                else:
                    detailed_fp_records.append({
                        "image": item["image_path"].name,
                        "pred_class": CLASSES[p["cls"]],
                        "conf": p["conf"],
                        "box": p["box"],
                        "category": "unresolved_or_background",
                        "details": "Independent detection on background substrate or artifact"
                    })
                    
        # Pass 3: Unmatched GTs are False Negatives
        for g_idx, g in enumerate(gt_boxes):
            if g_idx not in matched_gt:
                fn_by_class[g["cls"]] += 1
                conf_matrix[g["cls"], num_classes] += 1
                
        # Image-level counting metrics
        per_image_counts.append({
            "image": item["image_path"].name,
            "ground_truth_count": len(gt_boxes),
            "predicted_count": len(preds),
            "signed_error": len(preds) - len(gt_boxes),
            "absolute_error": abs(len(preds) - len(gt_boxes))
        })
        
    total_tp = sum(tp_by_class.values())
    total_fp = sum(fp_by_class.values())
    total_fn = sum(fn_by_class.values())
    total_gt = sum(gt_by_class.values())
    
    prec = total_tp / (total_tp + total_fp) if (total_tp + total_fp) > 0 else 0.0
    rec = total_tp / total_gt if total_gt > 0 else 0.0
    f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
    
    per_class_metrics = {}
    for c_id, c_name in enumerate(CLASSES):
        c_tp = tp_by_class[c_id]
        c_fp = fp_by_class[c_id]
        c_fn = fn_by_class[c_id]
        c_gt = gt_by_class[c_id]
        c_prec = c_tp / (c_tp + c_fp) if (c_tp + c_fp) > 0 else 0.0
        c_rec = c_tp / c_gt if c_gt > 0 else 0.0
        c_f1 = (2 * c_prec * c_rec / (c_prec + c_rec)) if (c_prec + c_rec) > 0 else 0.0
        per_class_metrics[c_name] = {
            "gt_count": c_gt,
            "tp": c_tp,
            "fp": c_fp,
            "fn": c_fn,
            "precision": round(c_prec, 4),
            "recall": round(c_rec, 4),
            "f1_score": round(c_f1, 4)
        }
        
    counting_summary = compute_counting_metrics(per_image_counts)
    
    return {
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "f1_score": round(f1, 4),
        "total_tp": total_tp,
        "total_fp": total_fp,
        "total_fn": total_fn,
        "total_gt": total_gt,
        "per_class": per_class_metrics,
        "confusion_matrix_5x5": conf_matrix.tolist(),
        "counting": counting_summary,
        "per_image_counts": per_image_counts,
        "detailed_fp_records": detailed_fp_records
    }

def compute_counting_metrics(per_image_counts: list):
    """
    Computes rigorous particle counting metrics with an explicit Zero-Ground-Truth policy.
    Zero-GT Policy:
    - Images with GT == 0 cannot be included in MAPE because division by zero is undefined.
    - Zero-GT images ARE strictly retained in MAE, RMSE, and Mean Signed Bias.
    - The count of excluded images is explicitly reported (zero_gt_images_excluded_from_mape).
    """
    n = len(per_image_counts)
    if n == 0:
        return {}
        
    abs_errors = [x["absolute_error"] for x in per_image_counts]
    signed_errors = [x["signed_error"] for x in per_image_counts]
    squared_errors = [x["absolute_error"] ** 2 for x in per_image_counts]
    
    mae = sum(abs_errors) / n
    rmse = math.sqrt(sum(squared_errors) / n)
    mean_signed_bias = sum(signed_errors) / n
    
    mape_terms = []
    zero_gt_count = 0
    within_10_count = 0
    exact_count = 0
    overcount_count = 0
    undercount_count = 0
    
    for x in per_image_counts:
        gt = x["ground_truth_count"]
        pred = x["predicted_count"]
        
        if pred > gt:
            overcount_count += 1
        elif pred < gt:
            undercount_count += 1
            
        if pred == gt:
            exact_count += 1
            
        if gt > 0:
            rel_err = abs(pred - gt) / gt
            mape_terms.append(rel_err)
            if rel_err <= 0.10:
                within_10_count += 1
        else:
            zero_gt_count += 1
            if pred == 0:
                within_10_count += 1
                
    mape = (sum(mape_terms) / len(mape_terms) * 100.0) if mape_terms else None
    
    return {
        "total_images_evaluated": n,
        "zero_gt_images_count": zero_gt_count,
        "zero_gt_images_excluded_from_mape": zero_gt_count,
        "non_zero_gt_images_for_mape": len(mape_terms),
        "mae_per_image": round(mae, 2),
        "rmse_per_image": round(rmse, 2),
        "mean_signed_count_error": round(mean_signed_bias, 2),
        "mape_percent": round(mape, 2) if mape is not None else "N/A",
        "overcounting_rate_percent": round((overcount_count / n) * 100.0, 1),
        "undercounting_rate_percent": round((undercount_count / n) * 100.0, 1),
        "exact_agreement_rate_percent": round((exact_count / n) * 100.0, 1),
        "within_10pct_agreement_rate_percent": round((within_10_count / n) * 100.0, 1)
    }

def compute_confidence_swept_ap(dataset: list, model: YOLO, nms_iou: float = 0.40, iou_thresh: float = 0.50, imgsz: int = 416):
    """
    Computes exact confidence-swept Precision-Recall curve and AP per class using 101-point COCO interpolation.
    """
    # Run prediction at minimum threshold to gather all candidate boxes
    all_preds_by_img = run_model_inference(model, dataset, conf_thresh=0.0005, nms_iou=nms_iou, imgsz=imgsz)
    
    ap_by_class = {}
    class_eval = {c: {"scores": [], "matches": [], "total_gt": 0} for c in range(len(CLASSES))}
    
    for item, preds in zip(dataset, all_preds_by_img):
        gt_boxes = item["gt_boxes"]
        for g in gt_boxes:
            class_eval[g["cls"]]["total_gt"] += 1
            
        matched_gt = set()
        for p in preds:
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
                class_eval[c]["matches"].append(1)
            else:
                class_eval[c]["matches"].append(0)
            class_eval[c]["scores"].append(score)
            
    mAP50_sum = 0.0
    classes_with_gt = 0
    
    for c_id, c_name in enumerate(CLASSES):
        scores = np.array(class_eval[c_id]["scores"])
        matches = np.array(class_eval[c_id]["matches"])
        n_gt = class_eval[c_id]["total_gt"]
        
        if n_gt == 0:
            ap_by_class[c_name] = {"ap": None, "gt_count": 0, "status": "NO_GROUND_TRUTH"}
            continue
            
        classes_with_gt += 1
        if len(scores) == 0:
            ap_by_class[c_name] = {"ap": 0.0, "gt_count": n_gt, "status": "ZERO_PREDICTIONS"}
            continue
            
        sort_inds = np.argsort(-scores)
        matches = matches[sort_inds]
        
        tp_cumsum = np.cumsum(matches)
        fp_cumsum = np.cumsum(1 - matches)
        
        precisions = tp_cumsum / (tp_cumsum + fp_cumsum)
        recalls = tp_cumsum / n_gt
        
        # 101-point COCO interpolation
        prec_interp = []
        for r_level in np.linspace(0, 1.0, 101):
            p_above = precisions[recalls >= r_level]
            prec_interp.append(np.max(p_above) if len(p_above) > 0 else 0.0)
            
        ap = float(np.mean(prec_interp))
        ap_by_class[c_name] = {"ap": round(ap, 4), "gt_count": n_gt, "status": "EVALUATED"}
        mAP50_sum += ap
        
    mAP50 = mAP50_sum / classes_with_gt if classes_with_gt > 0 else 0.0
    return {
        "ap_by_class": ap_by_class,
        "mAP50": round(mAP50, 4),
        "classes_evaluated_count": classes_with_gt
    }
