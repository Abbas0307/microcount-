# MICROCOUNT AI — PHASE 29: DETECTION RELIABILITY TECHNICAL AUDIT REPORT

**Date:** 2026-11-07  
**Scope:** Complete technical trace and audit of the uploaded-image inference pipeline  
**Governance:** Zero synthetic shortcuts, genuine model inference verification, strict mathematical integrity

---

## 1. END-TO-END INFERENCE PIPELINE TRACE

A comprehensive audit of the complete detection pipeline was conducted, tracing an uploaded environmental microscopy sample from raw byte input to final UI rendering:

```
Image Upload (Multipart/Base64)
  │
  ▼
Image Decoding (OpenCV imdecode BGR, dimension validation, 25MB safety ceiling)
  │
  ▼
Scientific Quality Assessment (Resolution, Laplacian variance focus, Mean luminance, Contrast std, Composite seam detection)
  │
  ├── Status: ANALYSIS BLOCKED ──► Pipeline halted; zero candidate detections generated
  ├── Status: COMPOSITE DETECTED ──► Suspended; single FOV selection required
  └── Status: READY / ACCEPTABLE ──► Downstream processing proceeds
        │
        ▼
Preprocessing (Raw optical normalization, 416x416 letterboxing with aspect ratio preservation; CLAHE disabled)
        │
        ▼
Model Selection (Candidate v3 reference standard @ conf 0.05 vs YOLO11n-P2 GPU @ conf 0.20/0.05)
        │
        ▼
Inference & Multi-Stage Gating (imgsz=416, iou=0.40, agnostic_nms=True)
        │
        ├── Stage 1: Raw candidate activations (conf >= 0.005)
        ├── Stage 2: Operating confidence thresholding (conf >= threshold)
        ├── Stage 3: Class-agnostic NMS filtering (IoU <= 0.40)
        └── Stage 4: Morphometric size gate (area bounds, feret >= 2.0 px, min_size_um)
              │
              ▼
Coordinate Transformation (Ultralytics padding reversal back to full image resolution)
              │
              ▼
Canonical Morphology Assignment (0=Fibre, 1=Fragment, 2=Film, 3=Pellet)
              │
              ▼
Morphometric Measurement (Feret length/width, area, perimeter, circularity, aspect ratio, calibrated µm vs uncalibrated px)
              │
              ▼
UI Results Rendering (4 KPI cards, horizontal morphology distribution, zero-state diagnostics, particle inventory table)
```

---

## 2. AUDIT FINDINGS: ROOT CAUSES OF PREVIOUS DETECTION INACCURACIES

Our audit identified five distinct root causes responsible for previous missed particles, incorrect counts, and false alarms:

### 2.1 Default Confidence Disconnect (0.25 vs Calibrated 0.05)
- **Problem:** The frontend `AiLab.jsx` initialized `confidenceThreshold` to `25%` (`0.25`).
- **Impact:** While Synthetic Baseline v1 operated at 0.25, the laboratory reference standard **Candidate v3** was calibrated at **`conf = 0.05`** (established in Phase 28). At confidence 0.25, Candidate v3 produced almost zero detections on genuine real microscopy samples. Users observed "missed particles" simply because the threshold was 5x higher than the model's calibrated operating point.
- **Correction:** Default threshold was aligned with Candidate v3's validated operating point (`5%` / `0.05`), with instant preset pills provided for `5% Conservative`, `20% Assisted`, and `50% High-Precision`.

### 2.2 Uncalibrated Preprocessing: Spurious Contrast-Limited Adaptive Equalization (CLAHE)
- **Problem:** `ImageQualityValidator.validate_and_preprocess` was applying LAB CLAHE enhancement on every incoming image prior to inference.
- **Impact:** As demonstrated in Phase 28 experiments, CLAHE amplifies high-frequency background noise and membrane pore diffraction halos, driving F1 down from 0.3670 to 0.2764 and causing spurious false positive detections on blank control filters.
- **Correction:** Automatic CLAHE was removed. The pipeline now operates on raw optical input with letterbox normalization, preserving raw optical integrity.

### 2.3 Non-Agnostic, High-IoU NMS Overlap Duplication
- **Problem:** Ultralytics `model.predict()` was called without specifying `iou=0.40` or `agnostic_nms=True`.
- **Impact:** Ultralytics defaulted to class-specific NMS with `iou=0.70`. Overlapping detections of different classes (e.g. Fragment and Film) or nearby particles with IoU between 0.40 and 0.70 were not suppressed, resulting in duplicate bounding boxes.
- **Correction:** Class-agnostic NMS with `iou=0.40` was explicitly enforced inside the predictor call (`iou=0.40, agnostic_nms=True`), eliminating duplicate overlaps.

### 2.4 Lack of Maximum Bounding-Box Area Bounds
- **Problem:** Size gating only filtered out particles with `feret_px < 2.0`, with no upper bound check.
- **Impact:** On unusual aspect-ratio images or high-contrast boundary images, the model occasionally produced whole-image frame bounding boxes.
- **Correction:** Enforced upper bounds `(bw * bh) <= 0.60 * w * h`, eliminating full-frame boundary artifacts.

### 2.5 Incomplete Morphology Review Signals
- **Problem:** When predictions had low local Michelson contrast or marginal confidence, they were still presented as normal detections without clear warning.
- **Impact:** Operators could not easily distinguish between clear particles and pore/dirt artifacts.
- **Correction:** Explicitly flagged `morphology_review_status = "MORPHOLOGY REVIEW REQUIRED"` for any particle with `michelson < 0.05` or `conf < 0.15`.

---

## 3. AUDIT SUMMARY TABLE

| Pipeline Stage | Previous State | Audited & Corrected State | Verification Status |
| :--- | :--- | :--- | :---: |
| **Image Preprocessing** | Forced CLAHE on all images | Raw optical normalization (CLAHE disabled) | **VERIFIED** |
| **Model Default Conf** | Hardcoded to 25% | Aligned to 5% for Candidate v3 (0.05) | **VERIFIED** |
| **NMS Suppression** | Default iou=0.7, class-specific | Benchmark iou=0.40, class-agnostic | **VERIFIED** |
| **Size Filtering** | Lower bound only (< 2 px) | Lower (< 2 px) & upper (> 60% area) bounds | **VERIFIED** |
| **Class Mapping** | Inconsistent label fallback | Canonical mapping (0=Fibre, 1=Fragment, 2=Film, 3=Pellet) | **VERIFIED** |
| **Uncertainty Flag** | Informal tier strings | Standardized `MORPHOLOGY REVIEW REQUIRED` | **VERIFIED** |
| **Quality Gate** | Binary pass/reject | 5 explicit scientific statuses | **VERIFIED** |
| **Calibration Gate** | Displayed unverified µm | Suppressed metric units when uncalibrated | **VERIFIED** |
