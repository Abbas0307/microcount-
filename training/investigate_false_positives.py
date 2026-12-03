"""
MicroCount AI — Phase 9: Visual False-Positive Investigation Engine
Categorizes every false-positive detection into recurring root causes:
Background noise, duplicate/split fragments, illumination gradients, meniscus edges, or unannotated real particles.
"""

import json
import cv2
import numpy as np
from pathlib import Path
from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parent.parent
TEST_IMG_DIR = BASE_DIR / "data" / "real" / "split" / "test" / "images"
TEST_LBL_DIR = BASE_DIR / "data" / "real" / "split" / "test" / "labels"
REPORTS_DIR = BASE_DIR / "data" / "reports"
FP_VIS_DIR = REPORTS_DIR / "false_positive_visualizations"
FP_VIS_DIR.mkdir(parents=True, exist_ok=True)

MODEL_PATH = BASE_DIR / "models" / "microcount_yolo_real_v2_opt.pt"
CLASSES = ["Fibre", "Fragment", "Film", "Pellet"]

def calc_iou(b1, b2):
    xA = max(b1[0], b2[0])
    yA = max(b1[1], b2[1])
    xB = min(b1[2], b2[2])
    yB = min(b1[3], b2[3])
    inter = max(0, xB - xA) * max(0, yB - yA)
    a1 = max(0, b1[2] - b1[0]) * max(0, b1[3] - b1[1])
    a2 = max(0, b2[2] - b2[0]) * max(0, b2[3] - b2[1])
    union = a1 + a2 - inter
    return inter / union if union > 0 else 0

def investigate_false_positives():
    print("=" * 70)
    print(" MICROCOUNT AI: PHASE 9 VISUAL FALSE-POSITIVE INVESTIGATION")
    print("=" * 70)
    
    model = YOLO(str(MODEL_PATH))
    test_imgs = sorted(list(TEST_IMG_DIR.glob("*.png")))
    
    fp_records = []
    category_counts = {
        "sub_threshold_background_noise": 0,
        "duplicate_or_split_detection": 0,
        "shadow_or_diffraction_halo": 0,
        "unannotated_faint_particle": 0,
        "morphology_class_mismatch": 0
    }
    
    for idx, img_p in enumerate(test_imgs):
        lbl_p = TEST_LBL_DIR / f"{img_p.stem}.txt"
        img = cv2.imread(str(img_p))
        h, w = img.shape[:2]
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        gt_boxes = []
        if lbl_p.exists():
            with open(lbl_p) as f:
                for line in f:
                    parts = line.strip().split()
                    if parts:
                        c_id, cx, cy, bw, bh = [float(x) for x in parts]
                        x1 = (cx - bw/2.0) * w
                        y1 = (cy - bh/2.0) * h
                        x2 = (cx + bw/2.0) * w
                        y2 = (cy + bh/2.0) * h
                        gt_boxes.append((int(c_id), [x1, y1, x2, y2]))
                        
        res = model.predict(source=str(img_p), conf=0.001, imgsz=416, verbose=False)[0]
        preds = []
        for box in res.boxes:
            b = box.xyxy[0].cpu().numpy()
            c = float(box.conf[0].cpu().numpy())
            cls_id = int(box.cls[0].cpu().numpy())
            preds.append((cls_id, c, [float(b[0]), float(b[1]), float(b[2]), float(b[3])]))
            
        # Match against GT
        matched_gt = set()
        for p_idx, (p_cls, p_conf, p_box) in enumerate(preds):
            best_iou = 0.0
            best_g_idx = -1
            best_overlap_any_cls = 0.0
            best_any_idx = -1
            
            for g_idx, (g_cls, g_box) in enumerate(gt_boxes):
                iou = calc_iou(p_box, g_box)
                if iou > best_overlap_any_cls:
                    best_overlap_any_cls = iou
                    best_any_idx = g_idx
                if g_idx not in matched_gt and p_cls == g_cls and iou > best_iou:
                    best_iou = iou
                    best_g_idx = g_idx
                    
            if best_iou >= 0.50:
                matched_gt.add(best_g_idx)
                # True positive, skip
                continue
                
            # Classify False Positive Root Cause
            # 1. Did it match a GT of different class?
            if best_overlap_any_cls >= 0.50:
                reason = "morphology_class_mismatch"
                detail = f"Overlaps {CLASSES[gt_boxes[best_any_idx][0]]} GT (IoU={best_overlap_any_cls:.2f}) but predicted {CLASSES[p_cls]}"
                category_counts["morphology_class_mismatch"] += 1
            # 2. Does it overlap another prediction with high IoU? (duplicate / split)
            elif any(calc_iou(p_box, other[2]) > 0.40 for o_idx, other in enumerate(preds) if o_idx != p_idx and other[1] >= p_conf):
                reason = "duplicate_or_split_detection"
                detail = "Overlaps another candidate prediction on the same physical particle"
                category_counts["duplicate_or_split_detection"] += 1
            # 3. Check local image intensity / gradient in bounding box
            else:
                bx1, by1 = max(0, int(p_box[0])), max(0, int(p_box[1]))
                bx2, by2 = min(w, int(p_box[2])), min(h, int(p_box[3]))
                crop = gray[by1:by2, bx1:bx2]
                if crop.size > 0:
                    local_std = float(np.std(crop))
                    local_min = float(np.min(crop))
                    # Faint particle candidate
                    if local_min < 85 and local_std > 12.0:
                        reason = "unannotated_faint_particle"
                        detail = f"Dark local contrast (min={local_min:.0f}, std={local_std:.1f}) indicates plausible unannotated particle"
                        category_counts["unannotated_faint_particle"] += 1
                    elif local_std < 6.0:
                        reason = "sub_threshold_background_noise"
                        detail = f"Flat uniform background (std={local_std:.1f}) triggered low-confidence logit"
                        category_counts["sub_threshold_background_noise"] += 1
                    else:
                        reason = "shadow_or_diffraction_halo"
                        detail = f"Diffraction gradient or surfactant shadow (std={local_std:.1f})"
                        category_counts["shadow_or_diffraction_halo"] += 1
                else:
                    reason = "sub_threshold_background_noise"
                    detail = "Zero-size or edge boundary activation"
                    category_counts["sub_threshold_background_noise"] += 1
                    
            if len(fp_records) < 100:
                fp_records.append({
                    "image": img_p.name,
                    "pred_class": CLASSES[p_cls],
                    "confidence": round(p_conf, 5),
                    "box": [round(x, 1) for x in p_box],
                    "suspected_cause": reason,
                    "detail": detail
                })
                
        # Save visualization for first 2 images
        if idx < 2:
            vis = img.copy()
            for g in gt_boxes:
                cv2.rectangle(vis, (int(g[1][0]), int(g[1][1])), (int(g[1][2]), int(g[1][3])), (0, 240, 183), 2)
            for p in preds:
                if p[1] >= 0.002: # Show top predictions
                    cv2.rectangle(vis, (int(p[2][0]), int(p[2][1])), (int(p[2][2]), int(p[2][3])), (230, 87, 36), 1)
            cv2.imwrite(str(FP_VIS_DIR / f"fp_audit_{img_p.stem}.png"), vis)
            
    total_fps = sum(category_counts.values())
    summary = {
        "total_false_positives_analyzed": total_fps,
        "cause_breakdown": {
            k: {
                "count": v,
                "percentage": round((v / total_fps * 100) if total_fps > 0 else 0, 2)
            }
            for k, v in category_counts.items()
        },
        "representative_samples": fp_records
    }
    
    out_file = REPORTS_DIR / "false_positive_review_collection.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
        
    print(f"\nFalse-Positive Investigation Summary (Total FPs: {total_fps}):")
    for k, v in summary["cause_breakdown"].items():
        print(f" - {k:35s}: {v['count']:5d} ({v['percentage']:.2f}%)")
    print(f"\n[+] Detailed collection written to: {out_file}")
    print("=" * 70)

if __name__ == "__main__":
    investigate_false_positives()
