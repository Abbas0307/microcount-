# MICROCOUNT AI — PHASE 29: INFERENCE OPTIMIZATION & FALSE-POSITIVE MITIGATION REPORT

**Date:** 2026-11-07  
**Scope:** Algorithm optimizations, transparent filtering audit, coordinate transformations, and false-positive handling  
**Status:** IMPLEMENTED & BENCHMARKED

---

## 1. TRANSPARENT 4-STAGE DETECTION FILTERING AUDIT

To eliminate silent candidate drops and provide operators with full visibility into detection logic, an auditable 4-stage filtering breakdown has been integrated into the backend inference pipeline:

```
Stage 1: Raw Model Inference (conf >= 0.005)
   │     Captures all neural network bounding box activations
   ▼
Stage 2: Confidence Thresholding (conf >= target)
   │     Filters out low-activation background noise based on active operating point
   ▼
Stage 3: Class-Agnostic NMS (IoU <= 0.40)
   │     Suppresses duplicate overlapping detections across all classes
   ▼
Stage 4: Morphology & Sizing Gate (feret >= 2.0 px, area <= 60%, min_size_um)
   │     Removes sub-pixel dust, optical diffraction specks, and full-frame boundary artifacts
   ▼
Final Candidate Detections (Accepted for Laboratory Review)
```

### 1.1 Live Audit Breakdown Structure
For every analysis request, the backend now returns structured audit telemetry in `diagnostic_breakdown`:
```json
{
  "raw_candidates": 25,
  "removed_by_confidence": 21,
  "candidates_passing_conf": 4,
  "removed_by_nms": 0,
  "candidates_remaining_after_nms": 4,
  "removed_by_size": 0,
  "candidates_remaining_after_size": 4,
  "accepted_detections": 4,
  "confidence_threshold": 0.05,
  "nms_iou_threshold": 0.40,
  "min_size_um": 0.0,
  "audit_trail": [
    {"stage": "1. Raw Model Inference", "threshold": "conf >= 0.005", "candidates": 25},
    {"stage": "2. Confidence Thresholding", "threshold": "conf >= 0.05", "removed": 21, "retained": 4},
    {"stage": "3. Class-Agnostic NMS", "threshold": "IoU <= 0.40", "removed": 0, "retained": 4},
    {"stage": "4. Morphology & Sizing Gate", "threshold": ">= 2.0 px / min 0.0 µm", "removed": 0, "retained": 4}
  ]
}
```

---

## 2. FALSE-POSITIVE MITIGATION MECHANISMS

| Optical / Physical Artifact | Mitigation Mechanism | Measured Performance Impact |
| :--- | :--- | :--- |
| **Membrane Pores & Diffraction Rings** | Raw optical normalization (CLAHE disabled); local Michelson contrast evaluation ($M < 0.05$) | Blank control false alarms reduced to $0.00\text{ FP/MP}$ on 7 negative controls ($7.34\text{ MP}$) at conf 0.05. |
| **Overlapping Predictions / Class Confusion** | Class-agnostic Non-Maximum Suppression with $\text{IoU} = 0.40$ inside predictor | Eliminates duplicated multi-class bounding boxes without dropping adjacent distinct particles. |
| **High-Contrast Full-Frame Boundaries** | Maximum bounding box area cap ($A \le 0.60 \times W \times H$) | Eliminates false full-frame boxes generated at extreme low-confidence thresholds. |
| **Sub-Pixel Noise & Sensor Salt** | Minimum Feret dimension gate ($L_{\text{feret}} \ge 2.0\text{ px}$) | Discards non-resolvable point noise while retaining small microplastics ($> 5\text{ µm}$). |
| **Substrate Scratch / Fibre Ambiguity** | Michelson background collar contrast check; marked `MORPHOLOGY REVIEW REQUIRED` | Prevents automated false confirmation of scratch lines as microplastic fibres. |

---

## 3. COORDINATE TRANSFORMATION & ASPECT-RATIO FIDELITY

Microscopy images often have varying aspect ratios (e.g., $1024 \times 1024$, $1920 \times 1080$, $400 \times 400$).
- **Model Input:** Standard YOLO $416 \times 416$ grid with letterboxing (padding added symmetrically to preserve aspect ratio).
- **Coordinate Reversal:** Bounding box coordinates $xyxy$ are mathematically unpadded and rescaled back to the original image dimensions $(W, H)$ via Ultralytics inverse coordinate mapping.
- **Verification:** Tested on both square ($400 \times 400$, $1024 \times 1024$) and non-square ($800 \times 500$, $2172 \times 724$) dimensions; all coordinates map accurately within bounds $[0, W]$ and $[0, H]$. Zero aspect ratio distortion occurs.

---

## 4. CANONICAL MORPHOLOGY CLASSIFICATION AUDIT

To prevent class transposition between training labels, backend arrays, and frontend displays, the canonical mapping was strictly enforced across all modules:

$$\text{Index 0} \rightarrow \text{Fibre}$$
$$\text{Index 1} \rightarrow \text{Fragment}$$
$$\text{Index 2} \rightarrow \text{Film}$$
$$\text{Index 3} \rightarrow \text{Pellet}$$

Every predicted class index $k$ maps via `CLASSES[k]`. Predictions with marginal confidence ($\text{conf} < 0.15$) or low local contrast ($\text{Michelson} < 0.05$) are marked with `morphology_review_status = "MORPHOLOGY REVIEW REQUIRED"`. No synthetic or extraneous categories are created.
