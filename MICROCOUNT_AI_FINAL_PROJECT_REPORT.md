# MICROCOUNT AI — FINAL PROJECT REPORT
## AI-Assisted Optical Microscopy Analysis for Suspected Microplastic Particle Detection & Morphometry
**Course:** Biology for Engineers  
**Academic Project Final Release**  
**Project Status:** Model Development Formally Closed & Release-Ready  
**Date:** November 2026  

---

## EXECUTIVE SUMMARY

Microplastic pollution poses an escalating threat to aquatic ecosystems, potable water distribution networks, and human health. Conventional environmental monitoring relies on manual visual enumeration under stereomicroscopes—a tedious, subjective process characterized by operator fatigue, high inter-observer variability (30–70%), and substantial false-positive rates from inorganic debris and natural organic matter.

**MICROCOUNT AI** is an open-source, AI-assisted microscopy image-analysis platform developed specifically to address these bottlenecks in environmental water-filter monitoring. Designed under rigorous scientific principles, the platform integrates:
1. A **7-step automated analysis pipeline** spanning image validation, preprocessing, particle detection, segmentation, morphology classification, morphometric sizing, and publication-ready reporting.
2. A **dual-engine architecture** pairing deep learning object detection (YOLO11-Nano and specialized architectures) with a deterministic OpenCV morphological connected-components baseline.
3. Strict **scientific measurement integrity safeguards** ensuring uncalibrated inputs output pixel metrics only, physical mass estimation is suppressed without spatial calibration, volumetric concentration is withheld without recorded sample volumes, and optical detections are transparently designated as *suspected* microplastics requiring spectroscopic confirmation (FTIR/Raman).
4. An editorial, high-performance web interface adhering to an approved scientific design language (Midnight Black `#080B0C`, Acidic Lime `#B7F000`, Cobalt Blue `#2457E6`, Three.js interactive 3D particle droplet, and typography in Sora, Manrope, and IBM Plex Mono).
5. Comprehensive automated regression verification with **139/139 unit and integration tests passing across 14 test suites**.

Following a 21-phase research and model-development cycle culminating in a 100-epoch local NVIDIA GeForce RTX 4050 GPU training run and evaluation on a locked 14-image test set (655 ground-truth particles), the model-development cycle has formally closed. This report documents the complete scientific, engineering, algorithmic, and experimental findings of the MICROCOUNT AI project.

---

## 1. PROJECT MOTIVATION & PROBLEM STATEMENT

### 1.1 The Environmental Microplastic Crisis
Microplastics (synthetic polymer particles ranging from 1 µm to 5,000 µm in longest dimension) have permeated freshwater basins, estuarine environments, marine waters, and tap water supplies worldwide. Ingestion by aquatic biota leads to intestinal abrasion, endocrine disruption from plastic additives (phthalates, bisphenols), and bioaccumulation of persistent organic pollutants (POPs) adsorbed onto particle surfaces.

### 1.2 Laboratory Bottlenecks in Water Sample Monitoring
Standard regulatory frameworks (e.g., NOAA Marine Debris Program, ISO/TR 21960, European Marine Strategy Framework Directive) mandate collecting grab or trawl samples, vacuum filtering through 0.45 µm to 20 µm membrane filters, and inspecting the retentate under a stereomicroscope. This optical workflow suffers from severe limitations:
- **Severe Human Fatigue:** Manually counting hundreds of minute particles across a 47 mm filter disk requires 2 to 6 hours per filter.
- **High Subjectivity & Error:** Differentiating transparent or translucent micro-fragments from salt crystals, diatomaceous frustules, or cellulose fibers by eye yields error rates exceeding 50%.
- **Lack of Standardized Sizing:** Manual reticle oculars cannot systematically log major/minor Feret dimensions, aspect ratios, or circularity for every particle.
- **Reproducibility Gap:** Auditing manual counts across independent laboratories frequently yields counting discrepancies exceeding 40%.

### 1.3 MICROCOUNT AI Project Objectives
1. Build an automated, open, and reproducible computational pipeline to detect, classify, and size suspected microplastic particles on optical filter membranes.
2. Develop and benchmark deep learning object detection models against traditional computer vision morphological algorithms.
3. Enforce strict scientific integrity: avoid false polymer certainty, require calibration for physical dimensions, and flag detection uncertainty.
4. Deliver an intuitive, responsive, and visually refined laboratory application supporting human review and instant audit reporting.

---

## 2. EXISTING MICROSCOPY & SAMPLE PREPARATION WORKFLOW

MICROCOUNT AI is engineered to integrate seamlessly into existing environmental laboratory protocols:

```
[Water Sample (1-100 L)] 
       │
       ▼
[Chemical Digestion] ────────── 30% H2O2 / Fenton's Reagent (60°C, 24h) to degrade organic matter
       │
       ▼
[Vacuum Filtration] ─────────── 0.45 µm Nitrocellulose or Glass Fiber Membrane Filter
       │
       ▼
[Drying & Stabilization] ────── Desiccator cabinet (25°C, 12h)
       │
       ▼
[Stereomicroscopy] ──────────── Brightfield/Darkfield optical imaging (10x - 40x magnification)
       │
       ▼
[MICROCOUNT AI Analysis] ────── Automated 7-step CV pipeline (Image Validation → Report)
       │
       ▼
[Biologist Verification] ────── Interactive review, boundary adjustment, false-positive exclusion
       │
       ▼
[Spectroscopic Subsampling] ── Selected candidates submitted to µ-FTIR / Raman for chemical verification
```

---

## 3. SYSTEM ARCHITECTURE & 7-STEP ANALYSIS PIPELINE

MICROCOUNT AI executes a strictly sequential 7-step analysis pipeline designed to guarantee data integrity at every stage:

```
[Input Image Buffer]
       │
       ▼
Step 1: IMAGE VALIDATION ────────── Checks dimensions (>=400x400), blur (Laplacian var), exposure, OOD
       │
       ▼
Step 2: PREPROCESSING ───────────── LAB CLAHE local adaptive contrast equalization
       │
       ▼
Step 3: PARTICLE DETECTION ──────── Dual-engine dispatch: YOLO11 PyTorch/ONNX vs OpenCV Baseline
       │
       ▼
Step 4: SEGMENTATION ────────────── Sub-pixel contour boundary extraction & connected components
       │
       ▼
Step 5: CLASSIFICATION ──────────── Morphology categorization (Fibre, Fragment, Film, Pellet)
       │
       ▼
Step 6: MEASUREMENT ─────────────── Feret length/width, area, aspect ratio, circularity, size brackets
       │
       ▼
Step 7: REPORT & AUDIT OVERLAY ──── Annotated overlay rendering, CSV export, HTML laboratory certificate
```

### 3.1 Step 1: Image Validation
Incoming optical frames are evaluated by `ImageQualityValidator`:
- **Dimensionality:** Rejects images below 400 × 400 px.
- **Focus & Sharpness:** Computes Laplacian variance $\sigma^2_L$. Frames with $\sigma^2_L < 50.0$ are rejected as critically blurred; frames with $50.0 \le \sigma^2_L < 80.0$ pass with marginal sharpness warnings.
- **Exposure:** Evaluates mean grayscale luminance (rejection if $<25$ or $>245$) and saturation percentage ($>45\%$ saturated pixels rejected).
- **Out-of-Distribution Rejection:** Flags hyper-saturated non-microscopy graphics (HSV saturation $>120$ over $75\%$ of pixels).
- **Quality Assessment & Review Flagging:** Computes substrate contrast score (grayscale standard deviation), crowding index (Canny edge density), and assigns human review recommendations.

### 3.2 Step 2: Preprocessing
The image is converted to LAB color space where Contrast Limited Adaptive Histogram Equalization (CLAHE, clip limit 2.0, $8 \times 8$ grid) is applied exclusively to the luminance channel ($L$). This normalizes illumination gradients across filter membranes while preserving hue and saturation.

### 3.3 Step 3: Particle Detection (Dual-Engine Architecture)
Detection is dispatched cleanly without mixing predictions:
- **Engine A (Deep Learning):** YOLO11-Nano architecture operating on $416 \times 416$ inputs. Supports PyTorch `.pt` checkpoints and ONNX Runtime CPU execution.
- **Engine B (OpenCV Morphometric Baseline):** Deterministic adaptive Gaussian thresholding, morphological opening/closing with an elliptical structuring element, connected-component contour extraction, and non-maximum suppression (IoU threshold 0.40).

### 3.4 Step 4: Segmentation
Particles are delineated using sub-pixel contour fitting (`cv2.findContours` on local regions of interest), capturing irregular ragged borders characteristic of weathered environmental plastics.

### 3.5 Step 5: Particle Classification
Each candidate is categorized into one of four standard optical morphology classes:
1. **Fibre:** Elongated particles with aspect ratio $>3.0$, uniform width, and flexible contour curvature.
2. **Fragment:** Irregular, angular, non-spherical rigid shards with ragged fracture edges.
3. **Film:** Ultra-thin, translucent or transparent planar sheets with polygonal outlines.
4. **Pellet:** Spheroidal or cylindrical primary nurdles and microbeads with circularity $>0.80$.

### 3.6 Step 6: Measurement & Sizing
Geometric parameters are computed using Feret bounding principles:
- **Maximum Feret Dimension ($L$):** Longest caliper dimension across the particle contour.
- **Minimum Feret Dimension ($W$):** Minimum caliper dimension orthogonal to the length.
- **Aspect Ratio ($AR = L / W$)** and **Circularity ($C = 4\pi \cdot \text{Area} / \text{Perimeter}^2$)**.
- **Physical Calibration:** If calibration scale $S > 0$ ($\mu\text{m/px}$) is provided, dimensions are converted to $\mu\text{m}$, area to $\mu\text{m}^2$, and prolate ellipsoid mass is estimated ($V = \frac{4}{3}\pi \frac{L}{2} (\frac{W}{2})^2$, $\rho = 1.05 \text{ g/cm}^3$). If uncalibrated ($S \le 0$), all physical metrics and masses are strictly suppressed.
- **Size Fractions:** Particles are sorted into ISO/NOAA bins: $1\text{--}100\,\mu\text{m}$, $100\text{--}300\,\mu\text{m}$, $300\text{--}1000\,\mu\text{m}$, $1000\text{--}5000\,\mu\text{m}$, and $>5000\,\mu\text{m}$ (mesoplastics).

### 3.7 Step 7: Report Generation & Audit Overlay
Compiles high-resolution visual bounding overlays with class tags and dimensions, updates in-memory history cache, and exposes export endpoints for CSV data inventories and printable HTML audit certificates.

---

## 4. AI MODEL DEVELOPMENT HISTORY (PHASES 1–21)

The machine learning lifecycle for MICROCOUNT AI progressed across 21 structured phases:

| Phase | Milestone | Key Focus & Achievements |
| :--- | :--- | :--- |
| **Phase 1–6** | Foundation & Pipeline Setup | Built initial synthetic filter generator, OpenCV morphometry baseline, and FastAPI backend scaffolding. |
| **Phase 7–8** | Real Data Integration | Integrated genuine environmental microscopy data from Cornell University PEESE group. Conducted 15-epoch training on real brightfield images. |
| **Phase 9–10** | False-Positive Mitigation | Implemented blank filter membrane negative mining. Produced Candidate v3 (`microcount_yolo_real_v3_robust.pt`), achieving 39.4% precision and 0.220 F1. |
| **Phase 11–13** | External Validation & Uncertainty | Evaluated multi-magnification robustness and created 4-tier uncertainty engine (Michelson local contrast, test-time perturbation stability). |
| **Phase 14** | Small-Object Head Architecture | Designed YOLO11n-P2 architecture with stride-4 feature maps ($104 \times 104$) for sub-30 px particle detection. |
| **Phase 15** | Hard-Negative Training | Trained Model B (`microcount_yolo_hard_negative.pt`) on background membrane blanks, achieving 27.79% high-recall on test data. |
| **Phase 16–18** | Wet-Mount Generalization | Audited wet-mount and dark-field generalization; confirmed domain shift on translucent specimens. |
| **Phase 19** | Metric Reconciliation | Reconciled counting RMSE (56.18) and established locked test benchmark protocols. |
| **Phase 20** | Full Local GPU Training | Executed complete **100-epoch local training** of YOLO11n-P2 on NVIDIA GeForce RTX 4050 Laptop GPU (CUDA 12.4, AdamW, AMP). Checkpoint `microcount_yolo11n_p2_gpu_trained.pt` created. |
| **Phase 21** | Final Model Qualification | Evaluated 3 models on the locked 14-image test set. Discovered P2 pore false alarms. Formally rejected P2 promotion. Qualified ONNX export and parity. |

---

## 5. DATASET COMPOSITION & PROVENANCE

To avoid data leakage, dataset contamination, or unverified claims, all training, validation, and evaluation splits were strictly isolated:

```
Total Genuine Microscopy Dataset: 119 Images (Cornell University PEESE Group + Blank Negatives)
├── Training Split:   84 Images (70.6%) — Used strictly for backpropagation
├── Validation Split: 21 Images (17.6%) — Used strictly for checkpoint selection & threshold tuning
└── Locked Test Split: 14 Images (11.8%) — Evaluated exactly ONCE for final qualification (655 GT particles)
```

### 5.1 Morphology Distribution in Locked Test Set (14 Images)
- **Pellet:** 310 particles (47.3%)
- **Fragment:** 254 particles (38.8%)
- **Fibre:** 78 particles (11.9%)
- **Film:** 13 particles (2.0%)
- **Total Ground Truth:** 655 particles

---

## 6. TRAINING METHODOLOGY (PHASE 20 LOCAL GPU RUN)

The full local training run was executed in an isolated Python 3.12 GPU environment (`venv_gpu`) on dedicated hardware:
- **Hardware:** NVIDIA GeForce RTX 4050 Laptop GPU (6,141 MB VRAM, Compute Capability 8.9)
- **Driver / Framework:** NVIDIA Driver 576.02, CUDA 12.4, PyTorch 2.6.0+cu124, Ultralytics 8.4.202
- **Architecture:** YOLO11n-P2 (120 layers fused, 2.66M parameters, 4 detection heads: P2 stride 4, P3 stride 8, P4 stride 16, P5 stride 32)
- **Hyperparameters:** Image size 416, Batch size 1, Automatic Mixed Precision (AMP) enabled, Optimizer AdamW ($\text{lr}_0 = 0.001$, $\text{lrf} = 0.01$, Cosine schedule), Warmup epochs 3, Total epochs 100, Workers 0.
- **Execution Time:** 834.56 seconds (~13.9 minutes) for 100 complete epochs.
- **Checkpoint Selection:** Best checkpoint saved at **Epoch 85** based on validation fitness (`val_mAP50 = 0.2299`, `val_precision = 0.5756`, `val_recall = 0.2160`).
- **Overfitting Diagnosis at Epoch 100:** Validation classification loss exploded to 1106.08 and last checkpoint mAP@50 collapsed to 4.95%, demonstrating severe late-epoch overfitting and confirming Epoch 85 as the optimal checkpoint.

---

## 7. FINAL MODEL COMPARISON & LOCKED TEST BENCHMARK

All three qualified candidates were evaluated on the locked 14-image test set (655 ground truth particles). Two operating points were evaluated:
1. **Common Benchmark Operating Point ($\text{conf} = 0.005$):** Standard sensitivity threshold for small object detection.
2. **Validation-Calibrated Operating Point:** Optimal threshold determined strictly on validation data without test-set leakage.

### Table 7.1: Comprehensive Locked Test Set Benchmark (14 Images, 655 Ground Truth Particles)

| Model Name & Operating Point | Precision (%) | Recall (%) | F1 Score | mAP@50 (%) | Count MAE | Count RMSE | Signed Bias | False Positives |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Candidate v3 (Common $\text{conf}=0.005$)** | **38.18%** | 16.03% | **0.2258** | 4.69% | **29.14** | **45.14** | **-27.14** | **170** |
| **Candidate v3 (Calibrated $\text{conf}=0.040$)** | **57.89%** | 3.36% | 0.0635 | 4.69% | 44.07 | 54.34 | -44.07 | **16** |
| **YOLO11n-P2 GPU (Common $\text{conf}=0.005$)** | 12.85% | 23.97% | 0.1673 | **5.12%** | 62.21 | 66.79 | +40.50 | 1,065 |
| **YOLO11n-P2 GPU (Calibrated $\text{conf}=0.250$)** | 0.00% | 0.00% | 0.0000 | 5.12% | 46.79 | 56.18 | -46.79 | 0 |
| **Model B (Common $\text{conf}=0.005$)** | 6.12% | **27.79%** | 0.1004 | 3.64% | 194.50 | 208.74 | +165.50 | 2,790 |
| **Model B (Calibrated $\text{conf}=0.020$)** | 13.29% | 19.54% | 0.1582 | 3.64% | 60.14 | 68.31 | +22.00 | 832 |

### 7.2 Critical Scientific Findings from Evaluation

1. **Candidate v3 is the Superior Counting Standard:** Candidate v3 achieved the lowest Count MAE (29.14) and highest precision (38.18% at common threshold, 57.89% at calibrated threshold) among all models, with minimal false alarms (170 FP across 14 images).
2. **YOLO11n-P2 Production Promotion Formally Rejected:** Although P2 achieved the highest mAP@50 (5.12%) and superior True Positives (157 vs 105), its high-resolution P2 head ($104 \times 104$) triggered **1,065 false alarms** on circular pores of nitrocellulose membrane filters. Furthermore, at its validation operating point ($\text{conf} = 0.250$), P2 produced zero detections due to logit distribution shifts between validation and test domains. P2 is formally retained as a **Research Candidate Only**.
3. **Model B Demonstrates High Recall with High False Positives:** Model B captured the highest recall (27.79% at common threshold) but generated 2,790 false alarms (+165.50 signed bias). It remains preserved as an **Experimental High-Recall Reference**.
4. **Universal Pellet Failure Finding:** Across all three models, recall on the 310 test Pellets was 0.0%. Test pellets were optical beads photographed against dark-field glass substrates rather than white reflective membrane filters. Because the models had been regularized against dark substrate boundaries, they classified all visible pellet candidates as Fragments, revealing an optical substrate domain shift that requires future training data expansion.

---

## 8. MODEL GOVERNANCE & PRODUCTION ASSIGNMENT

To ensure complete scientific transparency and prevent accidental model substitution, MICROCOUNT AI enforces the following formal governance roles in `models/model_registry.json`:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ MICROCOUNT AI — FORMAL MODEL GOVERNANCE ASSIGNMENTS                         │
├────────────────────────────────┬────────────────────────────────────────────┤
│ Model Identifier               │ Governance Role & Laboratory Designation   │
├────────────────────────────────┼────────────────────────────────────────────┤
│ microcount_yolo_trained        │ Active UI Demonstration Baseline           │
│                                │ (Synthetic Proxy Checkpoint)               │
├────────────────────────────────┼────────────────────────────────────────────┤
│ microcount_yolo_real_v3_robust │ Locked Laboratory Reference Standard       │
│                                │ (Lowest Counting MAE: 29.14)               │
├────────────────────────────────┼────────────────────────────────────────────┤
│ microcount_yolo11n_p2_gpu_trained│ Experimental Research Candidate          │
│                                │ (P2 Architecture — NOT Promoted)           │
├────────────────────────────────┼────────────────────────────────────────────┤
│ microcount_yolo_hard_negative  │ Experimental High-Recall Reference         │
│                                │ (Model B — High Sensitivity Standard)      │
├────────────────────────────────┼────────────────────────────────────────────┤
│ opencv_baseline                │ Deterministic Morphometric Baseline        │
│                                │ (Classical Connected-Components Baseline)  │
└────────────────────────────────┴────────────────────────────────────────────┘
```

---

## 9. ONNX EXPORT & NUMERICAL PARITY AUDIT

To support cross-platform deployment without PyTorch or CUDA dependencies, YOLO11n-P2 GPU was exported to ONNX:
- **Output File:** `models/microcount_yolo11n_p2_gpu_trained.onnx`
- **File Size:** 10,551,273 bytes (~10.5 MB)
- **ONNX Opset:** Version 17
- **SHA-256 Hash:** `49a35ab29790357977e6b166c5bebebab591d1aa5710dc90d6c7a693483d01e2`
- **Parity Audit:** Audited across the 14 locked test images in `training/run_phase21_onnx_parity_audit.py`:
  - Mean raw absolute tensor difference: $4.76 \times 10^{-6}$
  - Maximum raw absolute tensor difference: $2.62 \times 10^{-3}$
  - Detection count match rate: **100.0% (14/14 images matched PyTorch counts identically)**

---

## 10. SCIENTIFIC LIMITATIONS & HONESTY DISCLOSURES

1. **Optical Morphology Only — No Chemical Confirmation:** MICROCOUNT AI performs visual morphology detection. It cannot confirm chemical polymer identity (Polyethylene, Polypropylene, PET, Nylon). Natural dyed fibers (cotton, linen, wool) and cellulose flakes frequently mimic synthetic polymers under brightfield microscopy. FTIR or Raman spectroscopy is mandatory for regulatory polymer confirmation per NOAA/ISO 24187 guidelines.
2. **Uncalibrated Scale Suppression:** If a user does not provide a spatial calibration scale ($\mu\text{m/px}$), all measurements are strictly reported in pixels (`px`). Estimated mass and volume are marked `N/A`.
3. **Volumetric Concentration Suppression:** Particles per litre is strictly suppressed unless the user provides certified filtration volume (L) and effective membrane filtration area ($\text{mm}^2$).
4. **Logit Calibration Notice:** Model confidence scores represent raw neural network output scores, not calibrated Bayesian posterior probabilities of microplastic authenticity.

---

## 11. AUTOMATED TEST SUITE & REGRESSION VERIFICATION

MICROCOUNT AI incorporates an exhaustive automated test suite covering algorithms, architectures, APIs, and safeguards:

```
Test Suite Execution Summary:
======================================================================
  Test Suite File                         Tests Run    Passed   Failed
----------------------------------------------------------------------
  test_phase10_suite.py                       7           7        0
  test_phase11_suite.py                      12          12        0
  test_phase12_dense_suite.py                12          12        0
  test_phase13_contrast_suite.py             11          11        0
  test_phase14_architecture_suite.py         13          13        0
  test_phase15_suite.py                      13          13        0
  test_phase16_suite.py                      10          10        0
  test_phase17_suite.py                      10          10        0
  test_phase18_suite.py                      10          10        0
  test_phase19_suite.py                       8           8        0
  test_phase20_suite.py                       6           6        0
  test_phase21_suite.py                       8           8        0
  test_phase22_completion_suite.py           10          10        0
  test_tile_merging.py                        9           9        0
======================================================================
  TOTAL REGRESSION TESTS                    139         139        0 (100%)
  TOTAL EXECUTION TIME: 7.97 seconds
======================================================================
```

---

## 12. CONCLUSION & FUTURE SCOPE

The model-development cycle for MICROCOUNT AI is formally closed. The system delivers a complete, audited, and demonstrable academic platform that bridges environmental science and computer engineering.

### Future Scope (Post-Project Roadmap)
1. **Multimodal Spectroscopic Integration:** Pair bounding box coordinates from MICROCOUNT AI with automated motorized microscope stages to guide µ-FTIR/Raman laser targeting directly to detected particles.
2. **Substrate Domain Adaptation:** Incorporate dark-field and fluorescence microscopy datasets (e.g., Nile Red staining) to eliminate the optical substrate domain shift identified in Pellet recall.
3. **Edge Deployment:** Deploy the optimized ONNX runtime onto edge microcontrollers or smart field microscopes for real-time shipboard and field-station water quality screening.
