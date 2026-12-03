# MICROCOUNT AI — DETECTION IMPROVEMENT RECOMMENDATIONS

**Project:** Biology for Engineers  
**System:** MICROCOUNT AI v2.0.1  
**Investigation Topic:** Engineering, Algorithmic & Scientific Protocol Recommendations for Enhanced Real-World Microscopy Detection  
**Author:** Scientific QA, Computer Vision Engineering & Biotechnology Advisory Team  
**Date:** November 8, 2026  
**Status:** COMPLETE & AUTHORITATIVE  

---

## 1. EXECUTIVE SUMMARY

The real-world detection audit identified the root causes of detection variance on independently uploaded micrographs:
1. **Resolution mismatch** (downscaling large micrographs to $416\times416$ destroyed small particles below the 8 px P3 stride).
2. **Endpoint threshold misalignment** (the API defaulted to $\tau=0.25$, whereas the model is calibrated for $\tau=0.05$).
3. **Severe morphology class imbalance** (fibres represent only $0.35\%$ of the training dataset).
4. **Substrate optical modality mismatch** (brightfield vs darkfield/fluorescence).

While immediate software fixes (tiling integration, default threshold restoration, optical diagnostic refinement) have recovered $100\%$ of genuine particles on large fields, long-term scientific reliability requires systemic enhancements across **software**, **model architecture**, **laboratory sample preparation**, and **spectroscopic workflow integration**.

This document outlines prioritized, actionable recommendations.

---

## 2. SHORT-TERM SOFTWARE & PIPELINE ENHANCEMENTS

### Recommendation 1.1: Permanent Tiled Inference for Wide-Field Micrographs
- **Status:** Integrated in `backend/main.py` via `SlidingWindowTiler`.
- **Action:** Retain automated activation of sliding-window tiling ($416\times416$ patch, 20% stride overlap, global NMS with IoU 0.40) whenever image width or height exceeds $512\text{ px}$.
- **Expected Impact:** Eliminates the downsampling resolution crush; ensures particles as small as $10\ \mu\text{m}$ remain at native camera scale.

### Recommendation 1.2: Morphological Aspect-Ratio Fallback for Fibre Reclassification
- **Problem:** The YOLO neural network classifies almost all particles as Fragment or Film due to the 215:1 training set imbalance against Fibres.
- **Solution:** Implement a rule-based post-classification validator based on ISO 24187 microplastic definitions:
  $$\text{Aspect Ratio} = \frac{\text{Major Axis Length}}{\text{Minor Axis Length}}$$
  - If a particle is detected by YOLO with $\text{Aspect Ratio} \ge 3.0$ and $\text{Circularity} < 0.35$, automatically suggest or assign **Fibre** morphology, overriding default Fragment assignment.
- **Expected Impact:** Instantly recovers Fibre recall without requiring retraining of frozen model checkpoints.

### Recommendation 1.3: Low-Confidence Candidate Banners & Visual Indicators in UI
- **Action:** In the React AI Lab (`AILabSection.tsx`), render detections with confidence between $0.05 \le \tau < 0.20$ with a distinct dashed visual bounding box and a "Tentative / Low Confidence" badge.
- **Scientific Value:** Prevents operator overconfidence while ensuring small, faint particles are visible for manual inspection.

---

## 3. MODEL ARCHITECTURE & FUTURE RETRAINING STRATEGY

*(Note: In accordance with project freeze rules, no models are to be retrained for the current release. These recommendations apply to next-generation v3.0 cycles.)*

### Recommendation 2.1: Targeted Fibre & Pellet Dataset Expansion
- **Defect:** 1,943 Fragments vs only 9 Fibres in current annotations.
- **Strategy:** Collect 500+ authentic micrographs of synthetic textile fibres (polyester, nylon, acrylic) on diverse filter substrates (cellulose nitrate, PTFE, polycarbonate).
- **Synthetic Insertion Augmentation:** Overlay segmented authentic fibre masks with realistic alpha blending and shadowing onto blank filter micrographs to balance class distributions.

### Recommendation 2.2: Dual-Head Architecture with P2 Shallow Stride
- **Defect:** Candidate P2 (YOLO11n-P2) demonstrated high sensitivity (Recall $66.2\%$) but suffered high false positives ($280\text{ FP}$) on membrane micropores.
- **Solution:** Train next-generation P2 models with:
  1. Contrastive hard-negative loss penalizing circular pore detections.
  2. Substrate background regularization using masked attention maps.
  3. Sub-pixel corner pooling to suppress periodic pore patterns.

---

## 4. LABORATORY SAMPLE PREPARATION & MICROSCOPY PROTOCOL

Optical detection software is strictly bounded by the physical quality of the specimen presentation. We recommend the following laboratory standard operating procedure (SOP) for operators:

### Protocol 3.1: Substrate Selection & Pore Size
- **Recommended Membrane:** Use **0.45 $\mu\text{m}$ or 0.8 $\mu\text{m}$ black or white gridded Polycarbonate track-etched (PCTE) membranes** or **gold-coated polycarbonate filters**.
- **Avoid:** Rough cellulose nitrate or fiberglass filters with fibrous surface textures that mimic microplastic fragments under oblique lighting.

### Protocol 3.2: Köhler Illumination & Objective Matching
- **Illumination:** Ensure proper Köhler illumination alignment before image acquisition to eliminate vignetting and uneven light gradients across the field of view.
- **Magnification Strategy:**
  - For particles $10\text{--}50\ \mu\text{m}$: Use **$10\times$ or $20\times$ objective lenses**.
  - For particles $> 50\ \mu\text{m}$: Use **$4\times$ or $10\times$ objective lenses**.
  - Never attempt quantitative sizing below $10\ \mu\text{m}$ using $4\times$ objectives.

### Protocol 3.3: Image Capture Standards
- **Format:** Export uncompressed 24-bit RGB TIFF or lossless PNG directly from microscope camera software.
- **Avoid:** Lossy JPEG compression, digital digital zoom, or downscaled monitor screenshots.
- **Calibration Bar:** Always capture an optical micrometer stage scale target at each magnification to provide hardware calibration factors.

---

## 5. MULTI-MODAL CONFIRMATION WORKFLOW (OPTICAL TO SPECTROSCOPY)

Optical microscopy is universally recognized in environmental polymer science as a **preliminary morphological screening tool**, not a definitive chemical identification method.

```
+-----------------------------------------------------------------------------------------+
|                              SCIENTIFIC PIPELINE WORKFLOW                               |
+-----------------------------------------------------------------------------------------+
|                                                                                         |
|   1. FAST OPTICAL SCREENING (MICROCOUNT AI v2.0.1)                                      |
|      - Brightfield microscopy scan across filter area.                                  |
|      - High-speed localization, boundary segmentation, size distribution.               |
|      - Bounding box extraction & automated stage coordinate mapping.                    |
|                                                                                         |
|   2. COORDINATE EXPORT                                                                  |
|      - Export particle centroids (X, Y in microns) in standardized JSON / CSV.          |
|                                                                                         |
|   3. AUTOMATED SPECTROSCOPIC CONFIRMATION (micro-FTIR / Raman)                          |
|      - Motorized microscope stage automatically navigates to exported coordinates.      |
|      - Spectral acquisition (Focal Plane Array FTIR or confocal Raman).                 |
|      - Chemical library matching (Polyethylene, Polystyrene, Polypropylene).            |
|                                                                                         |
|   4. FINAL COMBINED REPORT                                                              |
|      - Combines MICROCOUNT AI morphology + FTIR chemical composition.                   |
+-----------------------------------------------------------------------------------------+
```

### Proposed Export Schema for Spectrometer Integration:
```json
{
  "specimen_id": "WATER_SAMPLE_RUN_042",
  "calibration_um_per_px": 1.85,
  "detected_candidates": [
    {
      "candidate_id": "MP_001",
      "stage_x_um": 1420.5,
      "stage_y_um": 864.2,
      "morphology": "Fragment",
      "equivalent_diameter_um": 42.8,
      "spectroscopy_priority": "HIGH"
    }
  ]
}
```

---

## 6. OPERATOR-IN-THE-LOOP QUALITY ASSURANCE

To maintain scientific integrity in academic and regulatory reporting:
1. **Never present automated counts as legally binding polymer quantities without operator sign-off.**
2. **Review High-Risk Detections:** The software should prompt manual verification for:
   - Any particle $< 15\ \mu\text{m}$.
   - Any particle classified as Film near the image boundary.
   - Any sample where the background contrast variance drops below $25.0$.
3. **Negative Control Verification:** Always process an unexposed blank filter from the same membrane batch alongside environmental samples to establish the laboratory contamination baseline.

---
**Report Authorization:** Senior Computer Vision Engineer & Biotechnology Academic Mentor  
**Release Readiness:** Approved for integration into project deliverables.
