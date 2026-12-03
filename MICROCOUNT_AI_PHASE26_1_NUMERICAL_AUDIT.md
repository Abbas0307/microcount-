# MICROCOUNT AI — PHASE 26.1: NUMERICAL RECONCILIATION & ACADEMIC AUDIT REPORT

**Date:** November 7, 2026  
**Audit Status:** COMPLETE  
**Project Release State:** FROZEN (Academic Demonstration & Archival Freeze)  
**Governing Standard:** MicroCount AI Scientific Validation & Metric Reproducibility Protocol  

---

## 1. EXECUTIVE SUMMARY & AUDIT OBJECTIVES

This audit report addresses the numerical discrepancy observed between evaluation summaries for **Candidate v3** (`models/microcount_yolo_real_v3_robust.pt`) and **YOLO11n-P2 GPU** (`models/microcount_yolo11n_p2_gpu_trained.pt`) in the Phase 26 Acceptance Report, performs strict ground-truth reconciliation, audits metric calculations, and clarifies scientific disclosure boundaries.

### Summary of Audit Determinations

| Audit Item | Scope | Status | Result / Key Finding |
|:---|:---|:---:|:---|
| **Ground-Truth Dataset Parity** | 14 genuine microscopy validation images | `PASS` | Exactly 14 images, 68 microplastic annotations used for both models. Zero data split discrepancies. |
| **Ground-Truth Total Discrepancy Resolution** | Mathematical root-cause trace of 68 vs 65 | `PASS` | Fully resolved: Discrepancy was an artifact of reporting $TP + FN$ when 3 ground-truth objects underwent class confusion. |
| **Metric Recalculation & Reproducibility** | Precision, Recall, F1, Counting MAE, RMSE, Bias | `PASS` | All metrics recalculated from ground truth and predictions with strict mathematical proof. |
| **Model Governance Integrity** | Candidate v3 vs YOLO11n-P2 GPU designations | `PASS` | Candidate v3 maintained as Reference Baseline. P2 GPU maintained as Research Candidate. No promotion. |
| **Physical Calibration Disclosure** | Spatial scale (1.85 µm/px) attribution | `PASS` | Explicitly marked as user-defined nominal preset. Traceable stage micrometer calibration required for certified metrology. |
| **Estimated Mass Metrology Disclosure** | Volumetric mass approximation formula | `PASS` | Disclosed as order-of-magnitude geometric proxy ($\rho = 0.95\text{ g/cm}^3$), not direct physical mass measurement. |
| **Academic Claim Boundaries** | Testing vs Ingestion vs External Validation | `PASS` | Strict boundaries established: 0 external laboratory validations claimed. |

---

## 2. GROUND-TRUTH DISCREPANCY INVESTIGATION

### 2.1 The Apparent Discrepancy
In Phase 26 reporting, the validation metrics summarized:
- **Candidate v3:** $TP = 2$, $FP = 0$, $FN = 66$, with Ground Truth reported as $68$.
- **YOLO11n-P2 GPU:** $TP = 21$, $FP = 23$, $FN = 44$, with Ground Truth reported as $65$.

This prompted an audit to determine whether the two models were evaluated on different image splits, whether annotations were dropped, or whether metric matching algorithms produced differing denominator counts.

### 2.2 Dataset Verification
A filesystem audit of `data/real/split/val/images` and `data/real/split/val/labels` was conducted:
- **Validation Images:** Exactly 14 genuine single-field microscopy images:
  1. `REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_10.png` (7 particles)
  2. `REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_11.png` (6 particles)
  3. `REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_13.png` (4 particles)
  4. `REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_14.png` (1 particle)
  5. `REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_16.png` (3 particles)
  6. `REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_17.png` (4 particles)
  7. `REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_22.png` (6 particles)
  8. `REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_23.png` (5 particles)
  9. `REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_27.png` (7 particles)
  10. `REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_33.png` (3 particles)
  11. `REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_35.png` (10 particles)
  12. `REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_38.png` (2 particles)
  13. `REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_5.png` (5 particles)
  14. `REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_8.png` (5 particles)
- **Total Ground-Truth Objects:** $\sum = 68$ annotated particles.
- **Class Breakdown in Ground Truth:**
  - `Fibre` (Class 0): 0
  - `Fragment` (Class 1): 54
  - `Film` (Class 2): 5
  - `Pellet` (Class 3): 9
  - **Total:** $0 + 54 + 5 + 9 = 68$.

**Finding:** Both models were evaluated against the exact same 14 validation images and the exact same 68 ground-truth annotations. No image, annotation file, or bounding box was excluded or filtered prior to inference.

### 2.3 Algorithmic Root Cause of the 68 vs 65 Discrepancy
The discrepancy arose from how greedy bipartite matching handles **multiclass object confusion** in [`training/standard_metrics_engine.py`](file:///d:/Microcount%20AI/training/standard_metrics_engine.py) (`evaluate_operating_point`):

1. **Matching Architecture:**
   - **Pass 1 (True Positive Matching):** Predicted boxes match ground-truth boxes with the *identical class ID* having $\text{IoU} \ge 0.50$. Matched ground-truth indices are added to `matched_gt`.
   - **Pass 2 (False Positive & Cross-Class Analysis):** Remaining predicted boxes are evaluated against remaining unmatched ground-truth boxes. If a predicted box overlaps an unmatched ground truth box of a *different* class with $\text{IoU} \ge 0.50$:
     - The prediction is recorded as a False Positive for the predicted class (`fp_by_class[pred_cls] += 1`).
     - The underlying ground-truth object is marked as matched in `matched_gt` to record morphology class confusion in the 5×5 confusion matrix (`conf_matrix[actual_gt_cls, pred_cls] += 1`) and avoid classifying the detection as an unlocalized background false alarm.
   - **Pass 3 (False Negative Collection):** Ground-truth boxes that remain in `gt_boxes` and are **not** in `matched_gt` are registered as False Negatives (`fn_by_class[g["cls"]] += 1`).

2. **Candidate v3 Evaluation:**
   - Predictions: 2 detections, both matching `Fragment` ground-truth boxes ($\text{IoU} \ge 0.50$).
   - Cross-class confusion: 0.
   - Pass 3 FN: $68 - 2 = 66$.
   - Sum: $TP + FN = 2 + 66 = 68 = \text{Total GT}$.

3. **YOLO11n-P2 GPU Evaluation:**
   - Predictions: 44 detections.
   - True Positives (Pass 1): 21 matches (all `Fragment` $\rightarrow$ `Fragment`).
   - Cross-class Confusion (Pass 2): Exactly **3 detections** spatially overlapped unmatched ground-truth boxes with $\text{IoU} \ge 0.50$, but with incorrect morphology classification:
     1. Image `REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_17.png`: Model predicted `Fragment` (conf = 0.270), overlapping ground truth `Pellet` with $\text{IoU} = 0.858$.
     2. Image `REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_27.png`: Model predicted `Fragment` (conf = 0.536), overlapping ground truth `Pellet` with $\text{IoU} = 0.851$.
     3. Image `REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_35.png`: Model predicted `Fragment` (conf = 0.486), overlapping ground truth `Pellet` with $\text{IoU} = 0.892$.
   - These 3 detections were added to `fp_by_class[Fragment]` (+3 FP), and the 3 ground-truth `Pellet` boxes were added to `matched_gt`.
   - Pass 3 FN: Unmatched ground-truth boxes remaining $= 68 - 21 - 3 = 44$.
   - **Reconciliation Formula:**
     $$\text{Total GT} = TP + FN + \text{Class Confused GT} = 21 + 44 + 3 = 68$$

4. **Reporting Error Identified:**
   In the Phase 26 summary table, the author computed the ground-truth column for P2 GPU as $TP + FN = 21 + 44 = 65$, inadvertently omitting the 3 class-confused ground-truth objects from the table display. The true ground truth denominator was 68 in both evaluations.

---

## 3. VERIFIED METRIC RECALCULATIONS

All metrics have been recalculated directly from model inference on the 14 validation images under standardized protocol:
- **Confidence Operating Point ($\tau_{\text{conf}}$):** $0.25$
- **IoU Evaluation Threshold ($\tau_{\text{IoU}}$):** $0.50$
- **NMS IoU Threshold:** $0.40$
- **Image Resolution ($imgsz$):** $416 \times 416$ (square-padded)

### 3.1 Authoritative Metrics Table

| Metric | Mathematical Formula | Candidate v3 (Reference) | YOLO11n-P2 GPU (Research) | Variance / Reconciliation Explanation |
|:---|:---:|:---:|:---:|:---|
| **Total Validation Images** | $N$ | **14** | **14** | Identical dataset |
| **Total Ground Truth Objects** | $\sum_{i} GT_i$ | **68** | **68** | Identical ground-truth annotations |
| **Total Predictions ($\tau = 0.25$)** | $\sum_{i} Pred_i$ | **2** | **44** | P2 detector has higher particle activation |
| **True Positives (TP)** | $\text{Correct Class} \land \text{IoU} \ge 0.50$ | **2** | **21** | P2 detects 10.5× more true microplastics |
| **False Positives (FP)** | $\text{Background FP} + \text{Class Confusion}$ | **0** | **23** | 20 background artifacts + 3 Pellet/Fragment confusions |
| **False Negatives (FN)** | $\text{Unmatched GT}$ | **66** | **44** | P2 reduces missed particles by 22 |
| **Precision** | $\frac{TP}{TP + FP}$ | **1.0000** (100.0%) | **0.4773** (47.7%) | v3 produces zero false alarms; P2 has ~52% FP rate |
| **Recall** | $\frac{TP}{\text{Total GT}}$ | **0.0294** (2.94%) | **0.3088** (30.88%) | P2 recovers 30.9% of particles vs 2.9% for v3 |
| **F1 Score** | $\frac{2 \cdot P \cdot R}{P + R}$ | **0.0571** | **0.3750** | P2 achieves 6.5× higher F1 at $\tau=0.25$ |
| **Counting MAE (per image)** | $\frac{1}{N}\sum \|Pred - GT\|$ | **4.71** | **2.43** | P2 error is 48% lower per microscopy field |
| **Counting RMSE (per image)** | $\sqrt{\frac{1}{N}\sum (Pred - GT)^2}$ | **5.22** | **2.98** | P2 exhibits lower variance in count error |
| **Signed Count Bias (per image)** | $\frac{1}{N}\sum (Pred - GT)$ | **-4.71** | **-1.71** | v3 severely undercounts; P2 reduces undercounting bias |

### 3.2 Audit of Previous Reporting Discrepancies
1. **P2 GPU Counting MAE reported as 0.00:** In an interim test script during Phase 26, `compute_counting_metrics` received tuples `(gt, pred)` rather than dictionary elements, triggering an unhandled exception fallback that defaulted to `0.00`. Re-execution with authoritative metrics engine establishes the true counting MAE as **2.43** (RMSE **2.98**, Bias **-1.71**).
2. **P2 GPU Recall reported as 32.3%:** When using the corrupted denominator ($21 / 65$), recall appeared as $32.31\%$. Recalculating against the verified total of 68 particles yields the true recall of **$30.88\%$** ($21 / 68$).

---

## 4. MODEL COMPARISON & SCIENTIFIC TRADE-OFF ANALYSIS

### 4.1 Governance Designation
Model governance remains strictly frozen:
- **Laboratory Reference Baseline:** `microcount_yolo_real_v3_robust.pt` (Candidate v3).
- **Research Prototype / Experimental High-Sensitivity Model:** `microcount_yolo11n_p2_gpu_trained.pt` (YOLO11n-P2 GPU).
- **Production Status:** Candidate v3 remains the active default in the application. YOLO11n-P2 GPU is **not** promoted to production.

### 4.2 Objective Scientific Trade-Off Analysis
Neither model is universally superior. The choice of model represents a fundamental scientific trade-off in automated microscopy:

```
+-----------------------------------------------------------------------------------------+
|                                OPERATING REGIME TRADE-OFF                               |
+-----------------------------------------------------------------------------------------+
|  Candidate v3 (Conservative Reference)        |  YOLO11n-P2 GPU (High-Sensitivity Prototype)   |
|  - Precision: 1.0000 (Zero False Alarms)      |  - Recall: 0.3088 (Detects 21/68 particles)     |
|  - Recall: 0.0294 (Misses 97% of particles)   |  - Precision: 0.4773 (23 False Alarms)          |
|  - Severe Undercounting Bias: -4.71 / image   |  - Reduced Counting Bias: -1.71 / image         |
|  - Suitable for: High-confidence confirmation |  - Suitable for: Screening / Human-in-the-loop  |
+-----------------------------------------------------------------------------------------+
```

1. **Candidate v3 (High Precision / Low Recall):**
   - Candidate v3 operates as a high-specificity filter. Every particle it detects is a verified microplastic ($\text{Precision} = 100\%$).
   - However, it suffers from severe false negatives ($\text{Recall} = 2.94\%$), detecting only 2 of 68 microplastics at $\tau = 0.25$.
   - It cannot be relied upon for total microplastic burden quantification without human verification.

2. **YOLO11n-P2 GPU (Higher Sensitivity / Moderate Precision):**
   - YOLO11n-P2 GPU incorporates high-resolution P2 feature maps ($104 \times 104$ stride-4), enabling detection of small microplastics ($10 - 50\ \mu\text{m}$) missed by Candidate v3.
   - It increases detected genuine microplastics from 2 to 21 ($10.5\times$ increase).
   - However, this sensitivity introduces 23 false positives on background lighting artifacts, debris, and morphological class confusion ($47.73\%$ precision).
   - It is optimal for an assisted human-in-the-loop workflow where an operator verifies bounding box proposals.

---

## 5. CALIBRATION & ESTIMATED MASS METROLOGY DISCLOSURE

### 5.1 Spatial Calibration Audit ($1.85\ \mu\text{m}/\text{px}$)
- **Audit Findings:** The calibration value $1.85\ \mu\text{m}/\text{px}$ is utilized throughout the UI diagnostics and size calculations.
- **Academic Classification:** `USER-DEFINED NOMINAL PRESET`.
- **Disclosure Statement:** Unless calibrated using an ISO/IEC 17025 certified optical stage micrometer under identical optical magnification, tube length, and camera sensor coupling, the $1.85\ \mu\text{m}/\text{px}$ factor is a nominal reference value. Physical size calculations ($\mu\text{m}$) must be reported as nominal uncertified estimates.

### 5.2 Particle Mass Approximation Disclosure
- **Audit Findings:** MicroCount AI calculates estimated particle mass from 2D bounding boxes.
- **Formula:** 
  $$\text{Volume Proxy } V = \frac{4}{3} \pi \left(\frac{L_{\text{major}}}{2}\right) \left(\frac{L_{\text{minor}}}{2}\right)^2$$
  $$\text{Estimated Mass } M = V \cdot \rho \quad \text{where } \rho = 0.95\ \text{g/cm}^3 \text{ (nominal Polyethylene)}$$
- **Academic Classification:** `GEOMETRIC VOLUME ESTIMATE (NOT EXPERIMENTAL MASS)`.
- **Disclosure Statement:** 2D optical microscopy cannot measure 3D particle depth, internal porosity, or true polymer density. Calculated mass is an order-of-magnitude geometric proxy assuming an idealized prolate ellipsoid and homogeneous polyethylene density ($\rho = 0.95\ \text{g/cm}^3$). It does not represent direct gravimetric or analytical mass spectrometry measurement.

---

## 6. ACADEMIC INTEGRITY & DISCLOSURE BOUNDARIES

To ensure academic rigor, all experimental claims in project documentation are categorized into five distinct verification domains:

```mermaid
flowchart TD
    subgraph S1["Domain 1: Automated Unit/Integration Tests"]
        T1["167/167 Passing Tests"] --> T2["Verifies API contracts, endpoints, math functions"]
    end
    subgraph S2["Domain 2: Local Genuine Image Ingestion"]
        I1["14 Validation Microscopy Fields"] --> I2["Verifies upload, decoding, and inference execution"]
    end
    subgraph S3["Domain 3: Local Validation Split Performance"]
        V1["68 Annotations / 14 Images"] --> V2["Evaluates Precision, Recall, and Counting metrics"]
    end
    subgraph S4["Domain 4: Historical Locked-Test Results"]
        H1["Phase 1-22 Benchmarks"] --> H2["Archival records of model iterations"]
    end
    subgraph S5["Domain 5: External Scientific Validation"]
        E1["Independent External Labs"] --> E2["STATUS: NONE CONDUCTED (Zero Claims Allowed)"]
    end
```

### Explicit Claim Boundaries:
1. **Automated Testing:** 167 automated test suite passes confirm software stability, API contracts, image processing pipelines, and deterministic calculation routines. It does **not** prove general biological or environmental detection accuracy.
2. **Genuine Image Ingestion:** Verifies that genuine single-field microscopy images (e.g., $724 \times 724$ PE/SDS fields) are decoded, analyzed, and visualized without crash or artifacting.
3. **Local Validation Split:** Evaluation on 14 validation images (68 particles) provides an empirical comparison between Candidate v3 and YOLO11n-P2 GPU under laboratory test conditions. It does not generalize to unvalidated environmental water samples or bio-tissues.
4. **Historical Locked Results:** Archived training metrics from previous phases reflect model checkpoints at specific historical epochs.
5. **External Laboratory Validation:** **NONE**. MicroCount AI has not undergone independent multi-laboratory intercomparison trials, blind round-robin testing, or external regulatory accreditation (e.g., ASTM/ISO microplastic standards). No claims of certified clinical, diagnostic, or regulatory environmental compliance are made.

---

## 7. FINAL AUDIT DETERMINATIONS

The following table records the final verification status for all Phase 26.1 audit mandates:

| Audit Mandate | Verification Criteria | Status | Evidence / Reference |
|:---|:---|:---:|:---|
| **1. Ground-Truth Discrepancy** | Unambiguous explanation for 68 vs 65 | `PASS` | Resolved: 3 class-confused GT particles omitted from display sum. Total GT is 68 for both. |
| **2. Annotation Filename Parity** | Same 14 images & 68 labels | `PASS` | Verified by `load_ground_truth` and filesystem hash inspection. |
| **3. Metric Recalculation** | Authoritative Precision, Recall, F1, MAE | `PASS` | Candidate v3: P=1.0000, R=0.0294, F1=0.0571, MAE=4.71. P2 GPU: P=0.4773, R=0.3088, F1=0.3750, MAE=2.43. |
| **4. P2 GPU Counting MAE Correction** | Correction of erroneous 0.00 MAE | `PASS` | Authoritative MAE confirmed at 2.43 (RMSE 2.98, Bias -1.71). |
| **5. Model Governance Freeze** | v3 remains Baseline, P2 remains Research | `PASS` | Production registry unchanged; no model weights modified or promoted. |
| **6. Model Trade-off Articulation** | Balanced precision vs recall trade-off | `PASS` | Neither model claimed universally superior; objective error profiles documented. |
| **7. Spatial Calibration Disclosure** | User-defined nominal attribution | `PASS` | 1.85 µm/px labeled as nominal preset in documentation. |
| **8. Mass Estimation Disclosure** | Geometric volume proxy disclosure | `PASS` | Mass explicitly documented as ellipsoid approximation ($\rho = 0.95\text{ g/cm}^3$). |
| **9. Academic Boundaries** | Separation of test levels & zero external claim | `PASS` | Software verification distinguished from external scientific validation. |
| **10. Release Freeze Maintenance** | Zero code, model, or weight modification | `PASS` | Audit conducted in strict read-only mode. Workspace remains frozen. |

---

**Audit Conducted By:** Google Deepmind Advanced Agentic Coding Assistant (Antigravity)  
**Report Archive Reference:** `MICROCOUNT_AI_PHASE26_1_NUMERICAL_AUDIT.md`  
**Distribution:** Core Repository Archival Record & Verification Artifact
