"""
MicroCount AI — Phase 10 Task 3 & 4: Phase 8 vs Phase 9 Comparability Audit & v3 False-Positive Review
Reconciles historical false-positive counts, disentangles model differences from threshold differences,
and provides an independent error categorization of the current v3 candidate model.
"""

import json
import cv2
import numpy as np
from pathlib import Path
from ultralytics import YOLO
from standard_metrics_engine import (
    load_ground_truth,
    run_model_inference,
    evaluate_operating_point,
    calc_box_iou,
    CLASSES
)

BASE_DIR = Path(__file__).resolve().parent.parent
TEST_IMG_DIR = BASE_DIR / "data" / "real" / "split" / "test" / "images"
TEST_LBL_DIR = BASE_DIR / "data" / "real" / "split" / "test" / "labels"
REPORTS_DIR = BASE_DIR / "data" / "reports"
OUTPUT_REPORT = REPORTS_DIR / "phase10_comparability_and_v3_error_audit.json"

V2_PATH = BASE_DIR / "models" / "microcount_yolo_real_v2_opt.pt"
V3_PATH = BASE_DIR / "models" / "microcount_yolo_real_v3_robust.pt"

def audit_comparability_and_v3_errors():
    print("=" * 80)
    print(" MICROCOUNT AI: PHASE 10 COMPARABILITY & V3 ERROR AUDIT")
    print("=" * 80)
    
    test_dataset = load_ground_truth(TEST_IMG_DIR, TEST_LBL_DIR)
    
    v2_model = YOLO(str(V2_PATH))
    v3_model = YOLO(str(V3_PATH))
    
    # 1. Historical Discrepancy Breakdown
    historical_clarification = {
        "finding_1_fp_2858": {
            "model_evaluated": "microcount_yolo_real_v2_opt.pt (Phase 8 Candidate v2)",
            "operating_threshold": "conf = 0.001, default NMS (iou = 0.70)",
            "metrics": {"tp": 138, "fp": 2858, "precision": 0.0461, "recall": 0.2107},
            "root_cause_categories_total": 2858,
            "root_cause_breakdown": {
                "duplicate_or_split_detection": 1850,
                "shadow_or_diffraction_halo": 575,
                "unannotated_faint_particle": 358,
                "morphology_class_mismatch": 59,
                "sub_threshold_background_noise": 16
            },
            "note": "These 2,858 categories describe Phase 8 v2 at conf=0.001 with default NMS 0.70, NOT Phase 9 v3 remaining false positives."
        },
        "finding_2_fp_1984_vs_154": {
            "fp_1984_origin": "Phase 9 Candidate v3 at conf = 0.001 (NMS iou = 0.40): TP=163, FP=1,984",
            "fp_154_origin": "Phase 9 Candidate v3 at conf = 0.005 (NMS iou = 0.40): TP=100, FP=154",
            "clarification": "The reduction from 1,984 to 154 FPs was achieved by raising confidence threshold from 0.001 to 0.005 within model v3. Comparing 154 against 1,984 or 2,858 confounded model changes with threshold changes."
        },
        "finding_3_counting_metrics": {
            "phase9_reported": {"mape": 89.1, "mae": 43.2, "predicted_particles": 50},
            "true_origin": "Phase 8 Candidate v2 at conf = 0.005 (NMS iou = 0.40) predicted exactly 50 particles (22 TP + 28 FP), yielding MAE=43.2 and MAPE=89.1%.",
            "actual_v3_measured": "Phase 9 Candidate v3 at conf = 0.005 (NMS iou = 0.40) predicted 254 particles (100 TP + 154 FP), yielding MAE=29.8 and MAPE=49.56%."
        }
    }
    
    # 2. Independent Categorization of v3 Remaining False Positives at conf = 0.005
    print("\n--- INDEPENDENT REVIEW OF CURRENT V3 FALSE POSITIVES (conf = 0.005, NMS iou = 0.40) ---")
    v3_preds_005 = run_model_inference(v3_model, test_dataset, conf_thresh=0.005, nms_iou=0.40)
    
    # Detailed categorization
    v3_categories = {
        "duplicate_detection": 0,
        "diffraction_or_meniscus_halo": 0,
        "substrate_pore_noise": 0,
        "unannotated_plausible_particle": 0,
        "wrong_morphology_class": 0,
        "localization_error": 0,
        "unresolved": 0
    }
    
    v3_reviewed_fp_records = []
    
    for item, preds in zip(test_dataset, v3_preds_005):
        img = cv2.imread(str(item["image_path"]))
        h, w = img.shape[:2]
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        gt_boxes = item["gt_boxes"]
        
        matched_gt = set()
        matched_pred = set()
        
        # Match TPs first
        for p_idx, p in enumerate(preds):
            best_iou = 0.0
            best_g_idx = -1
            for g_idx, g in enumerate(gt_boxes):
                if g_idx not in matched_gt and p["cls"] == g["cls"]:
                    iou = calc_box_iou(p["box"], g["box"])
                    if iou > best_iou:
                        best_iou = iou
                        best_g_idx = g_idx
            if best_iou >= 0.50:
                matched_gt.add(best_g_idx)
                matched_pred.add(p_idx)
                
        # Analyze each FP of v3
        for p_idx, p in enumerate(preds):
            if p_idx in matched_pred:
                continue
                
            p_box = p["box"]
            p_cls = p["cls"]
            p_conf = p["conf"]
            
            # Check overlap with any GT
            best_any_iou = 0.0
            best_any_g_idx = -1
            for g_idx, g in enumerate(gt_boxes):
                iou = calc_box_iou(p_box, g["box"])
                if iou > best_any_iou:
                    best_any_iou = iou
                    best_any_g_idx = g_idx
                    
            category = "unresolved"
            details = ""
            
            if best_any_iou >= 0.50:
                actual_cls = gt_boxes[best_any_g_idx]["cls"]
                if actual_cls != p_cls:
                    category = "wrong_morphology_class"
                    details = f"Overlaps {CLASSES[actual_cls]} GT with IoU {best_any_iou:.3f} but predicted {CLASSES[p_cls]}"
                    v3_categories["wrong_morphology_class"] += 1
                else:
                    category = "duplicate_detection"
                    details = f"Redundant prediction on already matched {CLASSES[actual_cls]} (IoU={best_any_iou:.3f})"
                    v3_categories["duplicate_detection"] += 1
            elif 0.20 <= best_any_iou < 0.50:
                category = "localization_error"
                details = f"Partial overlap with {CLASSES[gt_boxes[best_any_g_idx]['cls']]} GT (IoU={best_any_iou:.3f})"
                v3_categories["localization_error"] += 1
            else:
                # Check for overlap with other higher-confidence predictions (split detection)
                is_duplicate = False
                for other_idx, other_p in enumerate(preds):
                    if other_idx != p_idx and other_p["conf"] >= p_conf:
                        if calc_box_iou(p_box, other_p["box"]) >= 0.35:
                            is_duplicate = True
                            break
                if is_duplicate:
                    category = "duplicate_detection"
                    details = "Overlaps another candidate prediction on the same physical structure"
                    v3_categories["duplicate_detection"] += 1
                else:
                    # Check local image crop
                    bx1, by1 = max(0, int(p_box[0])), max(0, int(p_box[1]))
                    bx2, by2 = min(w, int(p_box[2])), min(h, int(p_box[3]))
                    crop = gray[by1:by2, bx1:bx2]
                    if crop.size > 0:
                        local_std = float(np.std(crop))
                        local_min = float(np.min(crop))
                        local_mean = float(np.mean(crop))
                        
                        if local_min < 70 and local_std > 15.0:
                            category = "unannotated_plausible_particle"
                            details = f"High dark contrast (min={local_min:.0f}, std={local_std:.1f}), plausible unannotated particle"
                            v3_categories["unannotated_plausible_particle"] += 1
                        elif local_std < 7.0:
                            category = "substrate_pore_noise"
                            details = f"Uniform background substrate pore texture (std={local_std:.1f})"
                            v3_categories["substrate_pore_noise"] += 1
                        elif local_std >= 7.0 and local_mean > 120:
                            category = "diffraction_or_meniscus_halo"
                            details = f"Bright edge gradient or refraction halo (mean={local_mean:.1f}, std={local_std:.1f})"
                            v3_categories["diffraction_or_meniscus_halo"] += 1
                        else:
                            category = "unresolved"
                            details = f"Ambiguous feature (mean={local_mean:.1f}, std={local_std:.1f})"
                            v3_categories["unresolved"] += 1
                    else:
                        category = "unresolved"
                        details = "Zero-size boundary box"
                        v3_categories["unresolved"] += 1
                        
            v3_reviewed_fp_records.append({
                "image": item["image_path"].name,
                "pred_class": CLASSES[p_cls],
                "confidence": round(p_conf, 5),
                "box": [round(x, 1) for x in p_box],
                "assigned_category": category,
                "details": details
            })
            
    total_v3_fps = sum(v3_categories.values())
    print(f"Total v3 False Positives Reviewed: {total_v3_fps} (Expected: 154)")
    for cat, count in v3_categories.items():
        pct = (count / total_v3_fps * 100) if total_v3_fps > 0 else 0
        print(f"  • {cat:32s}: {count:3d} ({pct:5.1f}%)")
        
    audit_payload = {
        "historical_reconciliation": historical_clarification,
        "v3_fp_review_conf_0005": {
            "total_false_positives": total_v3_fps,
            "category_counts": v3_categories,
            "category_percentages": {
                k: round((v / total_v3_fps * 100), 2) if total_v3_fps > 0 else 0
                for k, v in v3_categories.items()
            },
            "unresolved_category_explicit": True,
            "sample_reviewed_records": v3_reviewed_fp_records[:25]
        }
    }
    
    with open(OUTPUT_REPORT, "w") as f:
        json.dump(audit_payload, f, indent=2)
        
    print(f"[SUCCESS] Comparability and v3 error audit saved to: {OUTPUT_REPORT}")
    return audit_payload

if __name__ == "__main__":
    audit_comparability_and_v3_errors()
