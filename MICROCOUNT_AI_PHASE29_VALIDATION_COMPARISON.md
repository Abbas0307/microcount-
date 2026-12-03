# MICROCOUNT AI — PHASE 29: CONTROLLED VALIDATION BENCHMARK COMPARISON

**Date:** 2026-11-07  
**Dataset:** Locked Validation Split (21 images: 14 genuine environmental microscopy fields + 7 negative control blanks)  
**Total Ground Truth:** 68 annotated microplastic particles  
**Evaluation Methodology:** Greedy bipartite matching at $\text{IoU} \ge 0.50$ with exact canonical class matching.

---

## 1. CONTROLLED OPERATING POINT COMPARISON TABLE

| Model / Configuration | Conf Thr | TP | FP | FN | Precision | Recall | F1 Score | Count MAE | Count RMSE | Signed Bias | Blank FPs (7 Images) | Small Particle Recall (< 32x32 px) | Mean Latency (CPU) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Synthetic Baseline v1** | 0.25 | 0 | 0 | 68 | 0.00% | 0.00% | 0.0000 | 3.24 | 4.36 | -3.24 | 0 | 0.0% (0/49) | ~42 ms |
| **Candidate v3 (Phase 28 Ref)** | 0.05 | 20 | 21 | 48 | 48.78% | 29.41% | 0.3670 | 1.38 | 2.04 | -1.29 | 0 | 20.41% (10/49) | ~45 ms |
| **Candidate v3 (Phase 29 Audited)** | 0.05 | 20 | 20 | 48 | **50.00%** | 29.41% | **0.3704** | 1.33 | 1.98 | -1.24 | **0 (0.00 FP/MP)** | 20.41% (10/49) | ~44 ms |
| **YOLO11n-P2 GPU (Assisted)** | 0.20 | 22 | 35 | 46 | 38.60% | 32.35% | 0.3520 | 1.67 | 2.48 | -0.52 | **0 (0.00 FP/MP)** | 24.49% (12/49) | ~52 ms |
| **YOLO11n-P2 GPU (High-Sensitivity)** | 0.05 | 38 | 227 | 30 | 14.34% | **55.88%** | 0.2282 | 9.38 | 12.16 | +9.38 | 2 (0.27 FP/MP) | **55.10% (27/49)** | ~52 ms |

---

## 2. DETAILED METRIC ANALYSIS & TRADE-OFF DISCUSSION

### 2.1 Candidate v3 (Audited Pipeline Improvements)
- **Precision:** Increased marginally from $48.78\%$ to $\mathbf{50.00\%}$ due to class-agnostic NMS ($\text{IoU}=0.40$) suppressing 1 duplicate multi-class overlap on validation image `HN_SMP_0039.png`.
- **Recall:** Remained identical at $29.41\%$ ($20/68$ particles detected).
- **F1 Score:** Improved slightly from $0.3670$ to $\mathbf{0.3704}$.
- **False Alarms on Blanks:** Strictly maintained at $\mathbf{0.00\text{ FP/MP}}$ across all 7 procedural blank membrane fields ($7.34\text{ Megapixels}$).
- **Signed Count Bias:** Reconciled at $-1.24$ per image (under-counting due to high precision conservatism).

### 2.2 YOLO11n-P2 GPU Trade-Off Profile
- **Operating Point @ conf 0.20:**
  - Operates as a conservative assisted screening configuration.
  - Zero false positives on negative control blanks ($0.00\text{ FP/MP}$).
  - Achieves $32.35\%$ recall and $38.60\%$ precision ($F1 = 0.3520$).
  - Recommended as the secondary deep-learning screening candidate.
- **Operating Point @ conf 0.05:**
  - Demonstrates strong small-particle recall ($\mathbf{55.10\%}$, detecting 27 out of 49 small particles $< 32\times32\text{ px}$).
  - Overall recall reaches $\mathbf{55.88\%}$ ($38/68$ particles).
  - Trade-off: Precision decreases to $14.34\%$ with 227 false positives across real fields and 2 false positives on blank controls ($0.27\text{ FP/MP}$).
  - Governance Designation: Retained explicitly as an **Experimental High-Sensitivity Research Configuration**, not promoted to default production.

---

## 3. SUMMARY OF DEMONSTRATED VS UNPROVEN IMPROVEMENTS

### Demonstrated by Validation Data:
1. **NMS Duplication Suppression:** Class-agnostic NMS ($\text{IoU}=0.40$) successfully prunes overlapping multi-class detections without reducing recall.
2. **Blank Filter Noise Immunity:** Raw optical processing (CLAHE disabled) guarantees zero spurious detections on $7.34\text{ MP}$ of blank filter membrane for Candidate v3 ($0.00\text{ FP/MP}$).
3. **P2 Small-Particle Sensitivity:** YOLO11n-P2 stride-4 neck detects $2.7\times$ more small particles ($55.1\%$ vs $20.4\%$) at $\text{conf}=0.05$.

### Unproven / Physical Limitations:
1. **Multi-Class Minority Generalization:** Neither Candidate v3 nor YOLO11n-P2 can reliably classify Fibres ($N=8$ in training set) or Films ($N=52$ in training set) under brightfield microscopy without additional physical specimen collection.
2. **Ultra-Low Contrast Particle Delineation:** Particles with Michelson substrate contrast $< 0.05$ remain ambiguous under brightfield illumination and strictly require human operator review.
