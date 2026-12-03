"""
MicroCount AI — Phase 17: Wet-Mount Hard-Negative & Clean Blank Control Evaluation
Evaluates:
1. 18 wet-mount background patches (isolated from real sample margins)
2. 27 clean membrane blank controls (dry nitrocellulose filters)
Across:
- Production Demonstration Baseline (models/microcount_yolo_trained.pt)
- Candidate v3 Locked Reference (models/microcount_yolo_real_v3_robust.pt)
- Model B Hard-Negative Candidate (models/microcount_yolo_hard_negative.pt)
At historical (0.005) and validation-calibrated thresholds.
Reports:
- Total detections
- False detections per patch / image
- False detections per megapixel
- Confidence distributions
- Spatial distribution of false detections (boundary vs interior)
- Dominant artefact types (meniscus glare, edge refraction, pore texture)
"""

import os
import sys
import json
import cv2
import numpy as np
from pathlib import Path
from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = BASE_DIR / "models"
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = DATA_DIR / "reports"
OUTPUT_REPORT = REPORTS_DIR / "phase17_wet_mount_and_blank_evaluation.json"

MODELS_TO_EVALUATE = {
    "candidate_v3_reference": {
        "path": MODELS_DIR / "microcount_yolo_real_v3_robust.pt",
        "description": "Candidate v3 Locked Laboratory Reference",
        "historical_conf": 0.005,
        "calibrated_conf": 0.040
    },
    "model_b_hard_negative": {
        "path": MODELS_DIR / "microcount_yolo_hard_negative.pt",
        "description": "Model B Dry Blank Negative-Trained Candidate",
        "historical_conf": 0.005,
        "calibrated_conf": 0.020
    },
    "production_baseline": {
        "path": MODELS_DIR / "microcount_yolo_trained.pt",
        "description": "Production Demonstration Baseline",
        "historical_conf": 0.005,
        "calibrated_conf": 0.050
    }
}

def analyze_detections(model, img_path, conf_thresh, is_patch=False):
    img = cv2.imread(str(img_path))
    if img is None:
        return []
    h, w = img.shape[:2]
    
    # Run YOLO inference
    res = model.predict(source=str(img_path), conf=conf_thresh, imgsz=416, verbose=False)[0]
    
    detections = []
    for box in res.boxes:
        xyxy = box.xyxy[0].cpu().numpy().tolist()
        conf = float(box.conf[0].cpu().numpy())
        cls_id = int(box.cls[0].cpu().numpy())
        
        # Determine spatial location: margin (within 15% of border) or interior
        x1, y1, x2, y2 = xyxy
        cx = (x1 + x2) / 2.0
        cy = (y1 + y2) / 2.0
        
        is_margin = (cx < 0.15 * w or cx > 0.85 * w or cy < 0.15 * h or cy > 0.85 * h)
        spatial_zone = "boundary_margin" if is_margin else "sample_interior"
        
        # Analyze local patch texture under detection
        bx1, by1 = max(0, int(x1)), max(0, int(y1))
        bx2, by2 = min(w, int(x2)), min(h, int(y2))
        sub_img = img[by1:by2, bx1:bx2]
        if sub_img.size > 0:
            sub_gray = cv2.cvtColor(sub_img, cv2.COLOR_BGR2GRAY)
            p98 = float(np.percentile(sub_gray, 98))
            lap_var = float(cv2.Laplacian(sub_gray, cv2.CV_64F).var())
            if p98 > 240:
                artefact_type = "specular_led_glare"
            elif is_margin and lap_var > 150:
                artefact_type = "meniscus_edge_refraction"
            else:
                artefact_type = "membrane_pore_or_matrix_grain"
        else:
            artefact_type = "boundary_clipping"
            
        detections.append({
            "bbox_xyxy": [round(c, 1) for c in xyxy],
            "confidence": round(conf, 4),
            "class_id": cls_id,
            "spatial_zone": spatial_zone,
            "artefact_type": artefact_type
        })
    return detections

def run_evaluation():
    print("="*80)
    print("TASK 6: WET-MOUNT HARD-NEGATIVE & CLEAN MEMBRANE BLANK AUDIT")
    print("="*80)
    
    wet_mount_dir = DATA_DIR / "real_with_hard_negatives" / "real_background_patches"
    blank_dir = DATA_DIR / "background"
    
    wet_patches = sorted(list(wet_mount_dir.glob("*.png")))
    blank_images = sorted(list(blank_dir.glob("*.png")))
    
    print(f"Loaded {len(wet_patches)} wet-mount background patches.")
    print(f"Loaded {len(blank_images)} clean membrane blank controls.")
    
    total_wet_pixels = sum(cv2.imread(str(p)).shape[0] * cv2.imread(str(p)).shape[1] for p in wet_patches)
    total_blank_pixels = sum(cv2.imread(str(p)).shape[0] * cv2.imread(str(p)).shape[1] for p in blank_images)
    
    wet_mpx = total_wet_pixels / 1e6
    blank_mpx = total_blank_pixels / 1e6
    
    print(f"Wet-Mount Total Area: {total_wet_pixels:,} px ({wet_mpx:.4f} MPx)")
    print(f"Clean Blank Total Area: {total_blank_pixels:,} px ({blank_mpx:.4f} MPx)")
    
    results = {}
    
    for model_key, meta in MODELS_TO_EVALUATE.items():
        pt_path = meta["path"]
        if not pt_path.exists():
            print(f"Skipping {model_key}: checkpoint not found ({pt_path})")
            continue
            
        print(f"\nEvaluating Model: {meta['description']} ({pt_path.name})")
        model = YOLO(str(pt_path))
        
        model_results = {
            "checkpoint": pt_path.name,
            "description": meta["description"],
            "threshold_evaluations": {}
        }
        
        for thresh_name, conf in [("historical_conf", meta["historical_conf"]), ("calibrated_conf", meta["calibrated_conf"])]:
            print(f"  Running at {thresh_name} (conf = {conf})...")
            
            # 1. Wet-mount patches
            wet_detections = []
            wet_per_patch = []
            for p in wet_patches:
                dets = analyze_detections(model, p, conf, is_patch=True)
                wet_detections.extend(dets)
                wet_per_patch.append({
                    "patch": p.name,
                    "detection_count": len(dets),
                    "detections": dets
                })
                
            wet_total = len(wet_detections)
            wet_per_patch_avg = wet_total / len(wet_patches) if wet_patches else 0.0
            wet_per_mpx = wet_total / wet_mpx if wet_mpx > 0 else 0.0
            
            # 2. Clean blank controls
            blank_detections = []
            blank_per_img = []
            for b in blank_images:
                dets = analyze_detections(model, b, conf, is_patch=False)
                blank_detections.extend(dets)
                blank_per_img.append({
                    "image": b.name,
                    "detection_count": len(dets),
                    "detections": dets
                })
                
            blank_total = len(blank_detections)
            blank_per_img_avg = blank_total / len(blank_images) if blank_images else 0.0
            blank_per_mpx = blank_total / blank_mpx if blank_mpx > 0 else 0.0
            
            # Summarize artefact types and spatial zones for wet mount
            wet_artefacts = {}
            for d in wet_detections:
                t = d["artefact_type"]
                wet_artefacts[t] = wet_artefacts.get(t, 0) + 1
                
            wet_zones = {}
            for d in wet_detections:
                z = d["spatial_zone"]
                wet_zones[z] = wet_zones.get(z, 0) + 1
                
            model_results["threshold_evaluations"][thresh_name] = {
                "confidence_threshold": conf,
                "wet_mount_hard_negatives": {
                    "patch_count": len(wet_patches),
                    "total_megapixels": round(wet_mpx, 4),
                    "total_false_detections": wet_total,
                    "false_detections_per_patch": round(wet_per_patch_avg, 3),
                    "false_detections_per_megapixel": round(wet_per_mpx, 1),
                    "confidence_distribution": {
                        "min": round(min([d["confidence"] for d in wet_detections]), 4) if wet_detections else 0.0,
                        "mean": round(float(np.mean([d["confidence"] for d in wet_detections])), 4) if wet_detections else 0.0,
                        "max": round(max([d["confidence"] for d in wet_detections]), 4) if wet_detections else 0.0
                    },
                    "spatial_zone_breakdown": wet_zones,
                    "artefact_type_breakdown": wet_artefacts,
                    "per_patch_details": wet_per_patch
                },
                "clean_membrane_blanks": {
                    "image_count": len(blank_images),
                    "total_megapixels": round(blank_mpx, 4),
                    "total_false_detections": blank_total,
                    "false_detections_per_image": round(blank_per_img_avg, 3),
                    "false_detections_per_megapixel": round(blank_per_mpx, 1),
                    "confidence_distribution": {
                        "min": round(min([d["confidence"] for d in blank_detections]), 4) if blank_detections else 0.0,
                        "mean": round(float(np.mean([d["confidence"] for d in blank_detections])), 4) if blank_detections else 0.0,
                        "max": round(max([d["confidence"] for d in blank_detections]), 4) if blank_detections else 0.0
                    }
                }
            }
            
            print(f"    Wet Mount FPs: {wet_total} ({wet_per_mpx:.1f} / MPx) | Clean Blank FPs: {blank_total} ({blank_per_mpx:.1f} / MPx)")
            
        results[model_key] = model_results
        
    final_report = {
        "task": "PHASE 17: Wet-Mount Hard-Negative & Clean Blank Control Evaluation",
        "timestamp": "2026-11-05T15:14:00+05:30",
        "scientific_disclaimer": "The 18 background patches were extracted from confirmed particle-free margins (>= 12px buffer) of Cornell real sample images. They represent background candidates under wet-mount brightfield illumination; they do NOT constitute broad environmental water matrix generalization.",
        "evaluations": results
    }
    
    with open(OUTPUT_REPORT, "w", encoding="utf-8") as f:
        json.dump(final_report, f, indent=2)
    print(f"\nReport successfully saved to: {OUTPUT_REPORT}")

if __name__ == "__main__":
    run_evaluation()
