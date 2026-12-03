"""
MicroCount AI — Phase 12: Classical and Segmentation-Based Particle Counting Engine
Evaluates:
1. Distance-Transform + Watershed Segmentation (Euclidean peak local maxima)
2. Adaptive Contour Segmentation
3. Morphological Object Separation
Audits failure modes: Object merging, over-segmentation/fragmentation, membrane pore artifacts.
"""

from pathlib import Path
from typing import List, Dict, Any, Tuple
import numpy as np
import cv2

def run_watershed_segmentation(
    image: np.ndarray,
    min_particle_area: int = 15,
    max_particle_area: int = 100000,
    dist_peak_ratio: float = 0.35,
    blur_kernel: int = 3
) -> Dict[str, Any]:
    """
    Separates touching particles using Distance Transform and Marker-Controlled Watershed.
    """
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        bgr = image.copy()
    else:
        gray = image.copy()
        bgr = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
        
    h, w = gray.shape[:2]
    
    # 1. Preprocessing: Median blur to suppress membrane pores
    blurred = cv2.medianBlur(gray, blur_kernel)
    
    # Invert so particles (dark in brightfield) become bright foreground
    inverted = cv2.bitwise_not(blurred)
    
    # 2. Otsu thresholding with CLAHE contrast enhancement
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(inverted)
    _, thresh = cv2.threshold(enhanced, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    # Morphological noise removal
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    opening = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel, iterations=1)
    
    # 3. Sure background area (dilation)
    sure_bg = cv2.dilate(opening, kernel, iterations=2)
    
    # 4. Sure foreground area using Distance Transform
    dist_transform = cv2.distanceTransform(opening, cv2.DIST_L2, 5)
    max_dist = dist_transform.max()
    if max_dist > 0:
        _, sure_fg = cv2.threshold(dist_transform, dist_peak_ratio * max_dist, 255, cv2.THRESH_BINARY)
    else:
        sure_fg = np.zeros_like(opening)
    sure_fg = np.uint8(sure_fg)
    
    # 5. Unknown region
    unknown = cv2.subtract(sure_bg, sure_fg)
    
    # 6. Marker labelling
    num_markers, markers = cv2.connectedComponents(sure_fg)
    # Add one to all labels so that sure background is not 0, but 1
    markers = markers + 1
    # Mark the region of unknown with zero
    markers[unknown == 255] = 0
    
    # 7. Watershed algorithm
    markers_watershed = cv2.watershed(bgr, markers)
    
    # Extract segmented particles
    particles = []
    # Markers > 1 represent segmented objects
    for marker_id in range(2, num_markers + 1):
        mask = np.uint8(markers_watershed == marker_id)
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for cnt in contours:
            area = cv2.contourArea(cnt)
            if min_particle_area <= area <= max_particle_area:
                x, y, bw, bh = cv2.boundingRect(cnt)
                particles.append({
                    "box": [float(x), float(y), float(x + bw), float(y + bh)],
                    "area_px": float(area),
                    "perimeter_px": float(cv2.arcLength(cnt, True)),
                    "conf": 0.50, # Nominal confidence for classical segmentation
                    "cls": 0, # Fragment morphology default
                    "class_name": "Fragment",
                    "contour": cnt.tolist()
                })
                
    return {
        "method": "distance_transform_watershed",
        "particle_count": len(particles),
        "particles": particles,
        "marker_count": num_markers - 1
    }

def run_adaptive_contour_segmentation(
    image: np.ndarray,
    min_area: int = 15,
    max_area: int = 100000,
    block_size: int = 21,
    C: int = 5
) -> Dict[str, Any]:
    """
    Extracts particles via Adaptive Local Gaussian Thresholding.
    """
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image.copy()
        
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    thresh = cv2.adaptiveThreshold(
        blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, block_size, C
    )
    
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    cleaned = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel, iterations=1)
    
    contours, _ = cv2.findContours(cleaned, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    particles = []
    for cnt in contours:
        area = cv2.contourArea(cnt)
        if min_area <= area <= max_area:
            x, y, bw, bh = cv2.boundingRect(cnt)
            particles.append({
                "box": [float(x), float(y), float(x + bw), float(y + bh)],
                "area_px": float(area),
                "perimeter_px": float(cv2.arcLength(cnt, True)),
                "conf": 0.50,
                "cls": 0,
                "class_name": "Fragment"
            })
            
    return {
        "method": "adaptive_contour_thresholding",
        "particle_count": len(particles),
        "particles": particles
    }

def evaluate_segmentation_against_gt(
    dataset: List[Dict[str, Any]],
    segmentation_fn: callable,
    iou_thresh: float = 0.50
) -> Dict[str, Any]:
    """
    Benchmarks classical segmentation across the dataset against ground truth.
    Tracks: True Positives, False Positives (filter pores), False Negatives (missed),
    Object Merging, and Over-segmentation / Fragmentation.
    """
    try:
        from standard_metrics_engine import calc_box_iou
    except ModuleNotFoundError:
        from training.standard_metrics_engine import calc_box_iou
    
    tot_gt = 0
    tot_pred = 0
    tot_tp = 0
    tot_fp = 0
    tot_fn = 0
    
    merged_objects_count = 0
    fragmented_objects_count = 0
    pore_artifacts_detected = 0
    
    per_image_results = []
    
    for item in dataset:
        img_p = item["image_path"]
        img = cv2.imread(str(img_p))
        if img is None:
            continue
            
        gt_boxes = item["gt_boxes"]
        n_gt = len(gt_boxes)
        tot_gt += n_gt
        
        seg_res = segmentation_fn(img)
        preds = seg_res["particles"]
        n_pred = len(preds)
        tot_pred += n_pred
        
        matched_gt = set()
        matched_pred = set()
        gt_match_counts = {i: 0 for i in range(n_gt)}
        
        for p_idx, p in enumerate(preds):
            best_iou = 0.0
            best_g_idx = -1
            for g_idx, g in enumerate(gt_boxes):
                iou = calc_box_iou(p["box"], g["box"])
                if iou > best_iou:
                    best_iou = iou
                    best_g_idx = g_idx
                    
            if best_iou >= iou_thresh:
                gt_match_counts[best_g_idx] += 1
                if best_g_idx not in matched_gt:
                    matched_gt.add(best_g_idx)
                    matched_pred.add(p_idx)
            else:
                # Check if this prediction is a tiny membrane pore artifact (< 40 px^2)
                if p["area_px"] < 40.0:
                    pore_artifacts_detected += 1
                    
        # Check for multiple predictions matching the same GT (fragmentation)
        for g_idx, match_count in gt_match_counts.items():
            if match_count > 1:
                fragmented_objects_count += (match_count - 1)
                
        tp = len(matched_gt)
        fp = n_pred - len(matched_pred)
        fn = n_gt - tp
        
        tot_tp += tp
        tot_fp += fp
        tot_fn += fn
        
        per_image_results.append({
            "image": Path(img_p).name,
            "gt_count": n_gt,
            "pred_count": n_pred,
            "tp": tp,
            "fp": fp,
            "fn": fn
        })
        
    prec = tot_tp / max(1, tot_pred)
    rec = tot_tp / max(1, tot_gt)
    f1 = 2 * (prec * rec) / (prec + rec) if (prec + rec) > 0 else 0.0
    mae = float(np.mean([abs(r["pred_count"] - r["gt_count"]) for r in per_image_results]))
    mape = float(np.mean([abs(r["pred_count"] - r["gt_count"]) / max(1, r["gt_count"]) * 100 for r in per_image_results]))
    
    return {
        "method": segmentation_fn.__name__,
        "total_gt": tot_gt,
        "total_pred": tot_pred,
        "tp": tot_tp,
        "fp": tot_fp,
        "fn": tot_fn,
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "f1_score": round(f1, 4),
        "mae": round(mae, 2),
        "mape": round(mape, 2),
        "fragmented_objects": fragmented_objects_count,
        "pore_artifacts_detected": pore_artifacts_detected,
        "per_image": per_image_results
    }
