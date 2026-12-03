# MICROCOUNT AI — REAL SPECIMEN IMAGE FAILURE CASE ANALYSIS

**Project:** Biology for Engineers  
**System:** MICROCOUNT AI v2.0.1  
**Investigation Case:** Multiclass Microplastic Specimen (`REAL_PS_SDS_0.01mM_PS_3.1_10_7_21.png`)  
**Audit Team:** Senior Computer Vision Engineer, YOLO Specialist & Scientific QA Auditor  
**Date:** November 8, 2026  
**Status:** COMPLETE, REPRODUCED & VERIFIED  

---

## 1. REPRODUCTION OF THE REPORTED FAILURES

The newly evaluated specimen `REAL_PS_SDS_0.01mM_PS_3.1_10_7_21.png` ($400\times400\text{ px}$, 24-bit RGB) represents an authentic environmental stereomicroscopy capture of polystyrene (PS) particles dispersed on a microporous membrane substrate in the presence of surfactant (SDS 0.01 mM).

A side-by-side comparison between the original micrograph, the official reference annotations ($N=38$ ground-truth objects), and the current automated detector output ($N=24$ detections) was conducted to investigate all five reported concerns:

```
+---------------------------------------------------------------------------------------------------+
|                                  SIDE-BY-SIDE REPRODUCTION AUDIT                                  |
+------------------------------------+----------------------------------+---------------------------+
| (A) Original Specimen Micrograph   | (B) Reference Annotations (GT)   | (C) Model Detections      |
|     - Membrane pore textures       |     - 38 Ground-Truth Objects    |     - 24 Detections       |
|     - Large transparent film       |     - 1 Large Film (GT 32)       |     - 20 Fragment         |
|     - Cyan-blue curved band        |     - 1 Elongated Fibre (GT 6)   |     - 4 Film              |
|     - Fine irregular fragments     |     - 36 Fragments & Pellets     |     - 0 Fibre             |
+------------------------------------+----------------------------------+---------------------------+
```

---

## 2. DETAILED INVESTIGATION OF THE FIVE SPECIFIC CONCERNS

### Concern 1: Small detections appearing on circular dark membrane pores
- **Observation:** Six detections (Pred 1, 2, 10, 15, 17, 22) appeared on small, approximately circular dark features ($13\text{--}19\text{ px}$ diameter) across the membrane.
- **Physical Investigation:** Cross-sectional luminance profiling across these spots revealed a central dark core (minimum intensity 18–27/255) surrounded by an optical diffraction halo / membrane rim (mean intensity 157–172/255), producing an optical Michelson contrast of $0.60\text{--}0.81$.
- **Ground Truth Finding:** In the reference dataset (`REAL_PS_SDS_0.01mM_PS_3.1_10_7_21.txt`), the original human annotators **explicitly labeled these dark spots as Fragment (Class 1)**:
  - Pred 1 matched GT 1 ($x=137, y=351, \text{IoU}=0.58$)
  - Pred 2 matched GT 18 ($x=136, y=172, \text{IoU}=0.65$)
  - Pred 17 matched GT 0 ($x=111, y=377, \text{IoU}=0.50$)
- **Scientific Conclusion:** Under optical stereomicroscopy alone, distinguishing whether a $15\ \mu\text{m}$ dark circular feature is a spherical polystyrene micro-bead, a soot/dust particle, or a deep membrane pore is scientifically ill-posed. Presenting these features as "Confirmed Microplastics" is scientifically inaccurate. They must be designated as **"Tentative Optical Candidates"** requiring spectroscopic verification.

### Concern 2: The large transparent/angular object in the upper-right lacks adequate single-box localization
- **Observation:** The broad, angular transparent structure in the upper-right quadrant is not bound by a single enclosing detection. Instead, it is broken into multiple partial bounding boxes (Pred 19, 24, 9).
- **Root Cause Tracing:**
  1. The reference ground truth contains a massive film object (`GT 32`: $cx=225, cy=174, w=156, h=250$, area $39,000\text{ px}^2$, spanning $24.4\%$ of the entire field).
  2. Because transparent polymer films have low internal contrast relative to the nitrocellulose background, the neural network's holistic bounding box proposal received weak activation confidence ($\tau = 0.011\text{--}0.034$).
  3. When the operational confidence filter ($\tau = 0.05$) is applied, the holistic bounding box is filtered out.
  4. In contrast, the high-gradient peripheral edges of the film triggered local edge-fragment detections that exceeded the $\tau = 0.05$ threshold, creating fragmented disjoint detections.

### Concern 3: The long curved blue structure across the image
- **Observation:** A continuous cyan-blue band (Hue 60–100, Saturation > 30, spanning 11,591 pixels across $X=0\text{--}399$ and $Y=0\text{--}399$) traverses the field. Its detection and classification are unclear.
- **Root Cause Tracing:**
  1. **Bounding Box Limitation:** A 2D rectangular bounding box cannot compactly represent a thin, curved, meandering structure. An enclosing rectangle would cover the entire image ($400\times400\text{ px}$), with $> 90\%$ of the box area containing background substrate.
  2. **Class Imbalance:** In the 2,542 training annotations, **Fibres account for only 9 total objects ($0.35\%$)**. The model lacks sufficient positive priors to output the Fibre class (Class 0) on complex curves.
  3. **Disjoint Activation:** The network proposed multiple localized Fragment and Film boxes along high-contrast segments of the curved structure rather than a single unified object.
  4. **Scientific Requirement:** Accurate delineation of curved fibres requires **Instance Segmentation (polygons/masks)**, not rectangular bounding boxes.

### Concern 4: Crowded duplicate and fragmented predictions
- **Observation:** Several detections cluster tightly together (e.g., Pred 19 vs Pred 24, and Pred 8 vs Pred 16).
- **Root Cause Tracing:**
  - Standard Non-Maximum Suppression (NMS) in YOLO relies on Intersection-over-Union ($\text{IoU}$).
  - For Pred 19 ($115.8\times99.9\text{ px}$, area $11,568\text{ px}^2$) and Pred 24 ($66.6\times56.3\text{ px}$, area $3,750\text{ px}^2$):
    $$\text{Intersection} = 3,750\text{ px}^2 \quad (100\% \text{ of Pred 24})$$
    $$\text{IoU} = \frac{3,750}{11,568 + 3,750 - 3,750} = \frac{3,750}{11,568} = 0.324$$
  - Because $\text{IoU} = 0.324 < 0.40$ (the NMS threshold), standard NMS **fails to suppress Pred 24**, even though it is $100\%$ contained inside Pred 19!
  - Furthermore, Pred 19 is predicted as Film while Pred 24 is predicted as Fragment; class-specific NMS treats them as non-competing candidates.

### Concern 5: Pixel measurement calculation failure (The Ramanujan Perimeter Bug)
- **Observation:** In the particle telemetry payload, `perimeter_px` was reported as a **negative number** (`perimeter_px: -55.8`).
- **Mathematical Root Cause:** In `backend/measurement.py` (line 64), the bounding-box perimeter estimation formula was implemented as:
  $$\text{perimeter} = \pi \left[ \frac{3(w + h)}{2} - \sqrt{(3w + h)(w + 3h)} \right]$$
  In Ramanujan's first approximation for the perimeter of an ellipse, the formula requires **semi-axes** $a = w/2, b = h/2$:
  $$p \approx \pi \left[ 3(a + b) - \sqrt{(3a + b)(a + 3b)} \right] = \frac{\pi}{2} \left[ 3(w + h) - \sqrt{(3w + h)(w + 3h)} \right]$$
  The missing division by 2 on the radical term resulted in the expression inside brackets becoming strictly negative for all bounding boxes, yielding negative perimeters.
- **Correction Applied:** Repaired in `backend/measurement.py` using proper semi-axes $a = bw/2.0, b = bh/2.0$, restoring mathematically valid positive perimeters ($55.9\text{ px}$) and calibrated circularity ($0.996$).

---

## 3. AUDIT OF INFERENCE STAGES ON THE SPECIMEN

| Stage | Input Candidates | Output Candidates | Retention / Rejection Reason |
| :--- | :---: | :---: | :--- |
| **Stage 1: Raw YOLO Forward Pass ($\tau \ge 0.005$)** | N/A | **58** | Raw convolutional anchor-free proposals |
| **Stage 2: Operational Confidence Gate ($\tau \ge 0.05$)** | 58 | **24** | **34 candidates rejected** for low confidence ($0.005 \le \tau < 0.05$). Includes large holistic film proposals. |
| **Stage 3: Class-Agnostic NMS ($\text{IoU} \le 0.40$)** | 24 | **24** | 0 rejected; nested sub-boxes (IoU 0.324) escaped suppression |
| **Stage 4: Morphology & Size Gate ($> 2.0\text{ px}, < 60\%$ Area)** | 24 | **24** | 0 rejected; all within valid pixel dimensions |
| **Stage 5: Final Displayed Detections** | 24 | **24** | 20 Fragment, 4 Film, 0 Fibre, 0 Pellet |

---

## 4. SCIENTIFIC RECONCILIATION SUMMARY

1. **Membrane Pores:** Confirmed that the model reflects the training data's human annotations, which labeled $15\ \mu\text{m}$ circular dark spots as Fragments. These must be presented with clear uncertainty labeling.
2. **Large Transparent Film:** Fragmented due to low internal contrast of thin polymers causing whole-object proposals to fall below the $\tau = 0.05$ threshold.
3. **Fibre Structure:** Rectangular bounding-box detectors are mathematically unsuited for long curved fibres; training data contains only $0.35\%$ fibres.
4. **Duplicate Crowding:** Caused by sub-feature activation where smaller internal boxes have IoU $< 0.40$ with the parent box.
5. **Perimeter Math:** Mathematical formula defect in Ramanujan's ellipse perimeter repaired.

---
**Report Authorization:** Senior Computer Vision Engineer & Scientific QA Auditor  
**Audit Verification:** Reproducible via `scripts/run_real_upload_audit_test.py`.
