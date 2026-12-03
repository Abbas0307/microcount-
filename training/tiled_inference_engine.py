"""
MicroCount AI — Phase 12: Tiled Inference and Duplicate Control Engine
Implements:
1. Multi-scale & Tiled inference (full-image, 2x2, 3x3, custom tile sizes & overlaps)
2. Exact coordinate back-transformation with boundary clipping
3. Multi-strategy tile merging:
   - Class-agnostic NMS
   - Class-aware NMS
   - Center-distance matching
   - Weighted Boxes Fusion (WBF)
4. Protection of distinct adjacent particles from erroneous suppression
"""

import math
from typing import List, Dict, Any, Tuple, Optional
import numpy as np
import cv2
from ultralytics import YOLO

CLASSES = ["Fragment", "Pellet", "Film", "Fibre"]

def box_iou(boxA: List[float], boxB: List[float]) -> float:
    """Computes IoU between two boxes [x1, y1, x2, y2]."""
    xA = max(boxA[0], boxB[0])
    yA = max(boxA[1], boxB[1])
    xB = min(boxA[2], boxB[2])
    yB = min(boxA[3], boxB[3])
    
    inter = max(0.0, xB - xA) * max(0.0, yB - yA)
    areaA = max(0.0, boxA[2] - boxA[0]) * max(0.0, boxA[3] - boxA[1])
    areaB = max(0.0, boxB[2] - boxB[0]) * max(0.0, boxB[3] - boxB[1])
    union = areaA + areaB - inter
    return inter / union if union > 0 else 0.0

def clip_box(box: List[float], width: float, height: float) -> List[float]:
    """Clips box coordinates to image dimensions [0, width, 0, height]."""
    x1 = max(0.0, min(float(box[0]), width))
    y1 = max(0.0, min(float(box[1]), height))
    x2 = max(0.0, min(float(box[2]), width))
    y2 = max(0.0, min(float(box[3]), height))
    # Ensure x2 >= x1 and y2 >= y1
    if x2 < x1:
        x1, x2 = x2, x1
    if y2 < y1:
        y1, y2 = y2, y1
    return [x1, y1, x2, y2]

def generate_tiles(image_shape: Tuple[int, int], grid_n: int = 2, overlap: float = 0.20) -> List[Dict[str, Any]]:
    """
    Generates tile window coordinates for an NxN overlapping grid.
    Returns list of dicts with: tile_id, [x1, y1, x2, y2], width, height.
    """
    h, w = image_shape[:2]
    if grid_n <= 1:
        return [{
            "tile_id": 0,
            "coords": [0, 0, w, h],
            "w": w,
            "h": h
        }]
        
    # Calculate tile dimensions given grid_n and overlap
    # Total span = N * tile_size - (N-1) * (overlap * tile_size) = tile_size * (N - (N-1)*overlap)
    denom = grid_n - (grid_n - 1) * overlap
    tw = int(math.ceil(w / denom))
    th = int(math.ceil(h / denom))
    
    # Step sizes between tile starts
    step_x = (w - tw) / float(grid_n - 1)
    step_y = (h - th) / float(grid_n - 1)
    
    tiles = []
    tile_id = 0
    for r in range(grid_n):
        y1 = int(round(r * step_y))
        y2 = min(h, y1 + th)
        # Adjust y1 if y2 hits boundary
        if y2 == h:
            y1 = max(0, h - th)
            
        for c in range(grid_n):
            x1 = int(round(c * step_x))
            x2 = min(w, x1 + tw)
            if x2 == w:
                x1 = max(0, w - tw)
                
            tiles.append({
                "tile_id": tile_id,
                "row": r,
                "col": c,
                "coords": [x1, y1, x2, y2],
                "w": x2 - x1,
                "h": y2 - y1
            })
            tile_id += 1
            
    return tiles

def transform_box_to_image(tile_box: List[float], tile_coords: List[int], img_w: int, img_h: int) -> List[float]:
    """
    Transforms a box detected inside a tile to global image coordinates.
    tile_box: [bx1, by1, bx2, by2]
    tile_coords: [tx1, ty1, tx2, ty2]
    """
    tx1, ty1 = tile_coords[0], tile_coords[1]
    gx1 = tile_box[0] + tx1
    gy1 = tile_box[1] + ty1
    gx2 = tile_box[2] + tx1
    gy2 = tile_box[3] + ty1
    return clip_box([gx1, gy1, gx2, gy2], img_w, img_h)

def merge_predictions_nms(predictions: List[Dict[str, Any]], iou_thresh: float = 0.45, class_agnostic: bool = True) -> List[Dict[str, Any]]:
    """
    Standard Non-Maximum Suppression to merge predictions across overlapping tiles.
    """
    if not predictions:
        return []
        
    sorted_preds = sorted(predictions, key=lambda x: x["conf"], reverse=True)
    kept = []
    
    while sorted_preds:
        best = sorted_preds.pop(0)
        kept.append(best)
        remaining = []
        for p in sorted_preds:
            same_class = (p["cls"] == best["cls"])
            if class_agnostic or same_class:
                iou = box_iou(best["box"], p["box"])
                if iou < iou_thresh:
                    remaining.append(p)
            else:
                remaining.append(p)
        sorted_preds = remaining
        
    return kept

def merge_predictions_wbf(
    predictions: List[Dict[str, Any]],
    iou_thresh: float = 0.50,
    img_w: int = 400,
    img_h: int = 400
) -> List[Dict[str, Any]]:
    """
    Weighted Boxes Fusion (WBF): Clusters overlapping boxes of the SAME class and
    computes confidence-weighted average coordinates. Preserves distinct adjacent particles.
    """
    if not predictions:
        return []
        
    # Group by class to prevent cross-class fusion
    by_class = {}
    for p in predictions:
        c = p["cls"]
        by_class.setdefault(c, []).append(p)
        
    fused_predictions = []
    for c, preds in by_class.items():
        sorted_preds = sorted(preds, key=lambda x: x["conf"], reverse=True)
        clusters = [] # list of lists of boxes
        
        for p in sorted_preds:
            matched_cluster = None
            best_iou = 0.0
            for cluster in clusters:
                # Check IoU against cluster representative (weighted average)
                cluster_box = [
                    sum(b["box"][0] * b["conf"] for b in cluster) / sum(b["conf"] for b in cluster),
                    sum(b["box"][1] * b["conf"] for b in cluster) / sum(b["conf"] for b in cluster),
                    sum(b["box"][2] * b["conf"] for b in cluster) / sum(b["conf"] for b in cluster),
                    sum(b["box"][3] * b["conf"] for b in cluster) / sum(b["conf"] for b in cluster)
                ]
                iou = box_iou(p["box"], cluster_box)
                if iou >= iou_thresh and iou > best_iou:
                    best_iou = iou
                    matched_cluster = cluster
                    
            if matched_cluster is not None:
                matched_cluster.append(p)
            else:
                clusters.append([p])
                
        # Produce fused box for each cluster
        for cluster in clusters:
            weights = [b["conf"] for b in cluster]
            tot_w = sum(weights)
            fx1 = sum(b["box"][0] * b["conf"] for b in cluster) / tot_w
            fy1 = sum(b["box"][1] * b["conf"] for b in cluster) / tot_w
            fx2 = sum(b["box"][2] * b["conf"] for b in cluster) / tot_w
            fy2 = sum(b["box"][3] * b["conf"] for b in cluster) / tot_w
            
            # Merged confidence: maximum confidence observed across tiles
            max_conf = max(weights)
            # Clip to image bounds
            fused_box = clip_box([fx1, fy1, fx2, fy2], img_w, img_h)
            
            fused_predictions.append({
                "box": fused_box,
                "conf": round(float(max_conf), 4),
                "cls": c,
                "class_name": cluster[0]["class_name"],
                "fused_count": len(cluster)
            })
            
    return sorted(fused_predictions, key=lambda x: x["conf"], reverse=True)

def merge_predictions_center_distance(
    predictions: List[Dict[str, Any]],
    distance_thresh: float = 12.0,
    iou_thresh: float = 0.30
) -> List[Dict[str, Any]]:
    """
    Center-Distance Matching: Merges predictions if centers are within distance_thresh
    AND IoU >= iou_thresh, ensuring close but separate particles are not erroneously collapsed.
    """
    if not predictions:
        return []
        
    sorted_preds = sorted(predictions, key=lambda x: x["conf"], reverse=True)
    kept = []
    
    while sorted_preds:
        best = sorted_preds.pop(0)
        kept.append(best)
        b_box = best["box"]
        b_cx = (b_box[0] + b_box[2]) / 2.0
        b_cy = (b_box[1] + b_box[3]) / 2.0
        
        remaining = []
        for p in sorted_preds:
            p_box = p["box"]
            p_cx = (p_box[0] + p_box[2]) / 2.0
            p_cy = (p_box[1] + p_box[3]) / 2.0
            dist = math.hypot(b_cx - p_cx, b_cy - p_cy)
            iou = box_iou(b_box, p_box)
            
            # Merge condition: only suppress if both centers are very close AND boxes overlap
            if dist < distance_thresh and iou >= iou_thresh:
                pass # suppress duplicate
            else:
                remaining.append(p)
        sorted_preds = remaining
        
    return kept

def run_tiled_inference(
    model: YOLO,
    image_input: Any, # file path or numpy array
    grid_n: int = 2,
    overlap: float = 0.20,
    conf_thresh: float = 0.005,
    tile_nms_iou: float = 0.40,
    merge_method: str = "wbf", # "wbf", "class_agnostic_nms", "class_aware_nms", "center_distance"
    merge_iou: float = 0.45,
    tile_imgsz: int = 416
) -> Dict[str, Any]:
    """
    Executes complete tiled inference pipeline:
    1. Tile generation
    2. Model inference per tile
    3. Global coordinate transformation
    4. Merging & duplicate control
    """
    if hasattr(image_input, "__fspath__") or isinstance(image_input, (str, bytes)):
        img = cv2.imread(str(image_input))
    else:
        img = image_input
        
    if img is None:
        raise ValueError("Invalid image input for tiled inference.")
        
    h, w = img.shape[:2]
    tiles = generate_tiles((h, w), grid_n=grid_n, overlap=overlap)
    
    raw_tile_predictions = []
    
    for t in tiles:
        tx1, ty1, tx2, ty2 = t["coords"]
        tile_crop = img[ty1:ty2, tx1:tx2]
        
        # Skip invalid or empty crop
        if tile_crop.shape[0] == 0 or tile_crop.shape[1] == 0:
            continue
            
        results = model.predict(
            source=tile_crop,
            conf=conf_thresh,
            iou=tile_nms_iou,
            agnostic_nms=True,
            imgsz=tile_imgsz,
            verbose=False
        )[0]
        
        for box in results.boxes:
            b = box.xyxy[0].tolist()
            score = float(box.conf[0])
            cls_id = int(box.cls[0])
            
            # Transform to global image space
            global_box = transform_box_to_image(b, [tx1, ty1, tx2, ty2], w, h)
            
            raw_tile_predictions.append({
                "box": global_box,
                "conf": round(score, 4),
                "cls": cls_id,
                "class_name": CLASSES[cls_id] if cls_id < len(CLASSES) else "Unknown",
                "tile_id": t["tile_id"]
            })
            
    # Apply merge strategy
    if merge_method == "wbf":
        merged = merge_predictions_wbf(raw_tile_predictions, iou_thresh=merge_iou, img_w=w, img_h=h)
    elif merge_method == "class_agnostic_nms":
        merged = merge_predictions_nms(raw_tile_predictions, iou_thresh=merge_iou, class_agnostic=True)
    elif merge_method == "class_aware_nms":
        merged = merge_predictions_nms(raw_tile_predictions, iou_thresh=merge_iou, class_agnostic=False)
    elif merge_method == "center_distance":
        merged = merge_predictions_center_distance(raw_tile_predictions, distance_thresh=15.0, iou_thresh=merge_iou)
    else:
        raise ValueError(f"Unknown merge method: {merge_method}")
        
    return {
        "image_dimensions": [w, h],
        "grid_n": grid_n,
        "overlap": overlap,
        "tile_count": len(tiles),
        "raw_tile_detections": len(raw_tile_predictions),
        "merged_detections": len(merged),
        "merge_method": merge_method,
        "predictions": merged,
        "tiles": tiles
    }
