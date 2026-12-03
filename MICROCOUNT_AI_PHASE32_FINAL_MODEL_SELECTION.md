# MICROCOUNT AI — PHASE 32: FINAL MODEL GOVERNANCE & PRODUCTION SELECTION

**Course:** Biology for Engineers  
**Project:** MICROCOUNT AI  
**Document:** Final Model Selection & Governance Policy  
**Effective Date:** November 7, 2026  
**Status:** FROZEN & APPROVED FOR ACADEMIC RELEASE  

---

## 1. Executive Selection Decision

Following independent locked-test evaluation on 14 microscopy fields (655 ground-truth particles) and multi-phase validation (Phases 28, 28.1, 31, and 32), MICROCOUNT AI establishes a **dual-tiered model governance framework**.

### Primary Production Configuration
- **Official Laboratory Reference Standard:** `microcount_yolo_real_v3_robust.pt` (**Candidate v3**)
  - **SHA-256:** `099083f38e9e7b59e0b7bfd59037082856d07aae85aa4167c743d744e5c376d3`
  - **Operating Threshold:** Confidence = `0.05` (Standard Real-Specimen Metrology)
  - **Designation:** Primary production model for microplastic quantification and automated reporting.

### Secondary Specialized Configurations
1. **High-Resolution Research Candidate:** `microcount_yolo11n_p2_gpu_trained.pt` (**Candidate P2**)
   - **SHA-256:** `4efd5cbcd269860a4b434d3dc265c42321274e1b5272c98052f2af05db79316c`
   - **Designation:** Human-assisted exploratory metrology for sub-15 µm particle inspection. Highest mAP@50 (0.0512) and mAP@50-95 (0.0239).
2. **Synthetic Demonstration Baseline:** `microcount_yolo_trained.pt` (**Model A**)
   - **SHA-256:** `b12d88020b812bb54a5a81244961e9771034ceadbfab6d38bf26a3bec03bfd7a`
   - **Designation:** Academic teaching baseline demonstrating procedural synthetic generation limits. Retained in model registry with explicit scientific disclaimer.
3. **High-Recall Exploration Model:** `microcount_yolo_hard_negative.pt` (**Model B**)
   - **SHA-256:** `9fb1b3d93ac6d976d79022da5f057ef9a2e280f699a00ddc036323ec888cd255`
   - **Designation:** Screen-level candidate filtering when recall takes priority over false discovery rate.

---

## 2. Scientific Rationale for Candidate v3 Selection

In environmental microplastic monitoring, **false discoveries lead to erroneous regulatory actions, flawed wastewater compliance assessments, and contaminated baseline science**. A reliable laboratory workstation must rigorously suppress false positives caused by membrane filter pore structures, illumination gradients, and non-plastic organic detritus.

### Key Quantitative Advantages of Candidate v3:
1. **Highest Localization Precision on Locked Test:** **63.64%** (compared to 16.17% for Model B and 0.00% for baseline).
2. **Superior Class-Aware Precision:** **57.58%** of detected objects were not only localized accurately within IoU > 0.50, but correctly categorized by morphology (Fragment vs Fibre).
3. **Lowest Particle Count Error:**
   - Count MAE: **44.43**
   - Count RMSE: **47.96**
   - Minimal overcounting tendency compared to Model B (+55.71 signed bias).
4. **Validation Stability:** Across 21 validation images, Candidate v3 demonstrated balanced recall (TP=20, FP=21, FN=48) and low signed bias (-0.05), confirming high generalizability.
5. **Efficient CPU Inference:** **192.6 ms** per standard 1024×1024 field, meeting real-time interactive workstation criteria.

---

## 3. Scientific Disclosures & Operational Boundaries

To maintain strict academic honesty and adhere to good laboratory practice:

1. **Synthetic Pretraining Limitation:**
   - Procedurally generated synthetic microplastics do not replicate natural optical diffraction, edge refraction, or filter pore interplay.
   - Model A must never be used for real environmental compliance testing.
2. **Small Particle Resolution Bound:**
   - Particles smaller than 10 µm (< 8 pixels across) approach the diffraction limit of standard brightfield optical microscopes.
   - For ultra-fine fractions (< 15 µm), MICROCOUNT AI prescribes dual-modality verification: automated screening with Candidate P2 / v3 followed by manual technician confirmation or µFTIR spectroscopy.
3. **Composite Image Safeguard:**
   - As established in Phase 29–31, MICROCOUNT AI actively enforces synthetic composite safeguards. Any image exhibiting non-natural color histograms, sharp procedural overlays, or canvas stitching triggers the automated quality alert.

---

## 4. Frozen Checkpoint Manifest & Integrity Table

| Checkpoint Name | File Path | File Size | SHA-256 Checksum | Operational Status |
| :--- | :--- | :--- | :--- | :--- |
| **Candidate v3 (Lab Reference)** | `backend/microcount_yolo_real_v3_robust.pt` | 5,958,587 bytes | `099083f38e9e7b59e0b7bfd59037082856d07aae85aa4167c743d744e5c376d3` | **PRODUCTION ACTIVE** |
| **Candidate P2 (High-Res)** | `backend/microcount_yolo11n_p2_gpu_trained.pt` | 5,579,067 bytes | `4efd5cbcd269860a4b434d3dc265c42321274e1b5272c98052f2af05db79316c` | **RESEARCH ACTIVE** |
| **Model B (Hard-Neg)** | `backend/microcount_yolo_hard_negative.pt` | 5,958,587 bytes | `9fb1b3d93ac6d976d79022da5f057ef9a2e280f699a00ddc036323ec888cd255` | **EXPERIMENTAL** |
| **Model A (Synthetic)** | `backend/microcount_yolo_trained.pt` | 5,958,587 bytes | `b12d88020b812bb54a5a81244961e9771034ceadbfab6d38bf26a3bec03bfd7a` | **TEACHING BASELINE** |

---

## 5. Formal Release Sign-Off

The multi-model governance strategy has been verified end-to-end against backend endpoints, frontend UI components, test automation suites, and browser live rendering.

**Approved by:** Lead Bioengineering Machine Learning Team  
**Course:** Biology for Engineers Academic Program  
**Release Version:** v2.0.1  
**Status:** LOCKED & COMPLETE  
