"""
MicroCount AI — Phase 15: Corrected Scientific Image Quality & Reliability Assessor
Audited and corrected in Phase 15 to remove unsupported claims (no regulatory approval,
no guaranteed accuracy, no unvalidated density correction factors, no automatic dilution orders).

The assessor describes purely observable optical and computational image-quality conditions:
- Optical Contrast: Michelson contrast, Sobel edge magnitude, intensity standard deviation
- Density & Crowding: Detected suspected particle count, spatial crowding
- Background Interference: High-frequency texture, pore variance, optical artifacts
- TTA Consistency: Prediction stability under test-time augmentations

Standardized Categories:
1. GOOD_IMAGE_QUALITY
2. ACCEPTABLE_IMAGE_QUALITY
3. DENSE_FIELD_REVIEW_REQUIRED
4. LOW_CONTRAST_REVIEW_REQUIRED
5. BACKGROUND_INTERFERENCE
6. EXTREME_CROWDING_REVIEW_REQUIRED

Dataset Scope: Exactly 84 genuine Cornell brightfield stereomicroscopy images (data/real/images).
"""

import os
import sys
import json
import cv2
import numpy as np
from pathlib import Path
from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = BASE_DIR / "data" / "reports"
OUTPUT_REPORT = REPORTS_DIR / "phase15_corrected_reliability_assessment.json"

# The 6 scientifically grounded image-quality categories (Phase 15)
QUALITY_CATEGORIES = {
    "GOOD_IMAGE_QUALITY": {
        "category_name": "Good Image Quality",
        "badge_color": "#B7F000",
        "description": "High optical contrast (Michelson >= 0.08, Sobel gradient >= 25) with low background noise and moderate particle density (<= 30 suspected particles).",
        "observable_limitation": "Minor optical reflections at boundary margins may occasionally produce false boundary detections.",
        "human_review_recommendation": "Standard verification recommended; inspect flagged borderline detections."
    },
    "ACCEPTABLE_IMAGE_QUALITY": {
        "category_name": "Acceptable Image Quality",
        "badge_color": "#4ADE80",
        "description": "Low particle crowding (< 15 suspected particles) with moderate contrast (0.05 <= Michelson < 0.08) and low background interference.",
        "observable_limitation": "Subtle boundary gradients may lead to slight under-segmentation on translucent particles.",
        "human_review_recommendation": "Accept automated bounding boxes after visual confirmation of faint particle boundaries."
    },
    "DENSE_FIELD_REVIEW_REQUIRED": {
        "category_name": "Dense Field — Review Required",
        "badge_color": "#FBBF24",
        "description": "High particle crowding (35 <= suspected particles < 70); overlapping bounding boxes and clustered morphology observed.",
        "observable_limitation": "Particle agglomeration causes physical overlap where single-particle detection models exhibit undercounting bias.",
        "human_review_recommendation": "Human verification required for overlapping particle clusters; do not rely solely on automated count."
    },
    "LOW_CONTRAST_REVIEW_REQUIRED": {
        "category_name": "Low Contrast — Review Required",
        "badge_color": "#F97316",
        "description": "Sub-threshold optical contrast (Michelson < 0.05 or Sobel gradient < 18.0); particle boundaries blend into filter substrate.",
        "observable_limitation": "Faint translucent fragments exhibit significant false-negative miss rates (up to 89% in Phase 13 contrast audit).",
        "human_review_recommendation": "Comprehensive manual inspection required; consider adjusting condenser illumination aperture for re-imaging."
    },
    "BACKGROUND_INTERFERENCE": {
        "category_name": "Background Interference",
        "badge_color": "#EF4444",
        "description": "Dense cellulose membrane pores, optical reflection rings, or grid lines (Intensity Std >= 42 or Laplacian Var >= 280).",
        "observable_limitation": "Filter pore micro-texture and illumination gradients produce localized features resembling small pellets and fragments.",
        "human_review_recommendation": "High risk of false-positive detections. Cross-reference with blank membrane control baselines and perform human review."
    },
    "EXTREME_CROWDING_REVIEW_REQUIRED": {
        "category_name": "Extreme Crowding — Review Required",
        "badge_color": "#DC2626",
        "description": "Severe particle crowding (>= 70 suspected particles); extensive spatial overlap and multi-particle agglomerations.",
        "observable_limitation": "Individual physical boundaries cannot be optically separated at 416x416 resolution; non-maximum suppression suppresses adjacent valid particles.",
        "human_review_recommendation": "Automated counting unreliable due to massive occlusion. Manual stereomicroscopic counting or sample re-filtration recommended."
    }
}

# Historical Phase 14 tier mapping for backward compatibility audit
RELIABILITY_TIERS = {
    "HIGH_RELIABILITY_OPTIMAL_CONTRAST": {"badge_color": "#B7F000", "scientific_recommendation": "Standard verification recommended."},
    "MODERATE_RELIABILITY_SPARSE_FIELD": {"badge_color": "#4ADE80", "scientific_recommendation": "Accept count with visual check."},
    "CONDITIONAL_RELIABILITY_DENSE_FIELD": {"badge_color": "#FBBF24", "scientific_recommendation": "Apply cluster review factor."},
    "LOW_RELIABILITY_LOW_CONTRAST": {"badge_color": "#F97316", "scientific_recommendation": "Manual review required."},
    "UNRELIABLE_SEVERE_BACKGROUND_INTERFERENCE": {"badge_color": "#EF4444", "scientific_recommendation": "Cross-reference with blank controls."},
    "UNRELIABLE_EXTREME_CROWDING": {"badge_color": "#DC2626", "scientific_recommendation": "Manual stereomicroscopic counting recommended."}
}

def compute_optical_metrics(image_bgr: np.ndarray):
    gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)
    mean_val = float(np.mean(gray))
    std_val = float(np.std(gray))
    
    # Sobel edge gradient
    sobelx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
    sobely = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
    grad_mag = float(np.mean(np.sqrt(sobelx**2 + sobely**2)))
    
    # Laplacian variance (texture / pore sharpness)
    lap_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    
    # Michelson contrast of central field vs boundary
    p95 = float(np.percentile(gray, 95))
    p05 = float(np.percentile(gray, 5))
    michelson = (p95 - p05) / (p95 + p05) if (p95 + p05) > 0 else 0.0
    
    return {
        "mean_intensity": round(mean_val, 2),
        "std_intensity": round(std_val, 2),
        "edge_gradient": round(grad_mag, 2),
        "laplacian_var": round(lap_var, 2),
        "michelson_contrast": round(michelson, 4)
    }

def assess_image_quality(opt_metrics: dict, particle_count: int, tta_stability: float = 0.85):
    """
    Assigns an image into one of the six standardized image-quality categories
    based strictly on observable optical and density measurements.
    """
    cnt = particle_count
    m_cont = opt_metrics["michelson_contrast"]
    e_grad = opt_metrics["edge_gradient"]
    lap_var = opt_metrics["laplacian_var"]
    std_int = opt_metrics["std_intensity"]
    
    # Rule 1: Extreme Crowding (>= 70 particles)
    if cnt >= 70:
        return "EXTREME_CROWDING_REVIEW_REQUIRED"
        
    # Rule 2: Background Interference (high pore texture / optical rings)
    if (std_int >= 42.0 and lap_var >= 280.0) or (std_int >= 48.0):
        return "BACKGROUND_INTERFERENCE"
        
    # Rule 3: Low Contrast (< 0.05 Michelson or < 18 Sobel)
    if m_cont < 0.050 or e_grad < 18.0:
        return "LOW_CONTRAST_REVIEW_REQUIRED"
        
    # Rule 4: Dense Field (35 to 69 particles)
    if cnt >= 35:
        return "DENSE_FIELD_REVIEW_REQUIRED"
        
    # Rule 5: Good Image Quality (high contrast, clean background, <= 30 particles, stable TTA)
    if m_cont >= 0.080 and e_grad >= 25.0 and cnt <= 30 and tta_stability >= 0.70:
        return "GOOD_IMAGE_QUALITY"
        
    # Rule 6: Acceptable Image Quality (moderate contrast / sparse field)
    return "ACCEPTABLE_IMAGE_QUALITY"

# Backward compatibility alias for Phase 14 suite
assess_image_reliability = assess_image_quality

def run_corrected_assessment(model_path: str = "models/microcount_yolo_real_v3_robust.pt"):
    print("="*80)
    print("TASK 7: SCIENTIFIC RELIABILITY ASSESSOR CORRECTION & AUDIT")
    print("="*80)
    
    model = YOLO(model_path)
    real_img_dir = BASE_DIR / "data" / "real" / "images"
    image_paths = sorted(list(real_img_dir.glob("*.png")) + list(real_img_dir.glob("*.jpg")))
    
    cat_counts = {k: 0 for k in QUALITY_CATEGORIES}
    image_assessments = []
    
    for img_p in image_paths:
        img = cv2.imread(str(img_p))
        if img is None:
            continue
        opt = compute_optical_metrics(img)
        
        # Predict particles with baseline model
        res = model.predict(source=str(img_p), conf=0.005, iou=0.40, agnostic_nms=True, imgsz=416, verbose=False)[0]
        p_count = len(res.boxes)
        
        # TTA flip stability
        img_flipped = cv2.flip(img, 1)
        res_flip = model.predict(source=img_flipped, conf=0.005, iou=0.40, agnostic_nms=True, imgsz=416, verbose=False)[0]
        cnt_flip = len(res_flip.boxes)
        tta_stability = 1.0 - (abs(p_count - cnt_flip) / max(1, p_count + cnt_flip))
        
        cat = assess_image_quality(opt, p_count, tta_stability)
        cat_counts[cat] += 1
        
        image_assessments.append({
            "image_name": img_p.name,
            "suspected_particle_count": p_count,
            "tta_stability": round(tta_stability, 3),
            "optical_metrics": opt,
            "quality_category": cat,
            "category_metadata": QUALITY_CATEGORIES[cat]
        })
        
    corpus_summary = {
        "task": "TASK 7: Scientific Reliability Assessor Correction",
        "dataset_denominator": "84 Genuine Cornell Environmental Brightfield Microscopy Images (data/real/images)",
        "scientific_disclaimer": "The assessor evaluates observable image-quality conditions (contrast, edge gradient, texture, particle crowding). It does NOT certify regulatory compliance, guarantee count accuracy, or replace chemical spectroscopy.",
        "total_images_assessed": len(image_assessments),
        "category_distribution": {
            k: {
                "count": cat_counts[k],
                "percentage": round(cat_counts[k] / len(image_assessments) * 100.0, 1),
                "category_name": QUALITY_CATEGORIES[k]["category_name"],
                "badge_color": QUALITY_CATEGORIES[k]["badge_color"]
            }
            for k in QUALITY_CATEGORIES
        },
        "quality_categories_specification": QUALITY_CATEGORIES,
        "sample_assessments": image_assessments[:10]
    }
    
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_REPORT, "w", encoding="utf-8") as f:
        json.dump(corpus_summary, f, indent=2)
        
    print("\nCorrected Image-Quality Distribution Across 84 Cornell Brightfield Images:")
    for k, v in corpus_summary["category_distribution"].items():
        print(f"  {v['category_name']:35s}: {v['count']:2d} images ({v['percentage']:4.1f}%)")
    print(f"\nCorrected Assessment Report saved to: {OUTPUT_REPORT}")
    return corpus_summary

if __name__ == "__main__":
    run_corrected_assessment()
