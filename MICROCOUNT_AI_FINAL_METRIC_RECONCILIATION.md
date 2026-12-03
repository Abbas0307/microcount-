# MICROCOUNT AI — FINAL METRIC RECONCILIATION REPORT

**Project:** Biology for Engineers  
**System:** MICROCOUNT AI v2.0.1  
**Investigation Topic:** Scientific Metric Reconciliation, Matching Protocol Audits & Terminology Correction  
**Author:** Independent Scientific Software Auditor & Senior Computer Vision Engineer  
**Date:** November 8, 2026  
**Status:** **RECONCILED, GOVERNED & FROZEN**  

---

## 1. EXECUTIVE SUMMARY

During multi-phase evaluation of MICROCOUNT AI v2.0.1, different metric tables were produced across Phase 31, Phase 32, and subsequent real-specimen audits. An independent audit was conducted to reconcile these figures, eliminate confusion, and correct scientific arithmetic and statistical terminology.

### Key Audit Findings:
1. **Dataset Population Reconciliation:** The figures reported in Phase 32 ($44.43$ MAE, $63.6\%$ precision, $3.2\%$ recall) were computed strictly on the **quarantined 14-image locked test set** ($N=655$ ground-truth particles). In contrast, the recent validation audit ($1.38$ MAE, $65.9\%$ precision, $39.7\%$ recall) was evaluated strictly on the **21-image validation split** ($N=68$ ground-truth particles).
2. **Matching Protocol Reconciliation:** The Phase 32 manifest evaluated detections using pycocotools standard $\text{IoU} \ge 0.50$ with rigid class matching. The real-upload validation benchmarks utilized an $\text{IoU} \ge 0.25$ centroid/localization matching criterion, which accounts for boundary ambiguity in irregular microplastic fragments under stereomicroscopy.
3. **Statistical Terminology Correction:** The $86.2\%$ error rate reported for Candidate P2 is mathematically a **False Discovery Proportion (FDP)** ($\text{FP} / (\text{TP} + \text{FP}) = 280 / 325 = 86.15\%$), **NOT** a False Positive Rate (FPR). True Negatives are continuous background area, not countable discrete instances.
4. **Blank Control Scope:** Specificity is based on **7 evaluated blank control images** totaling **7.34 Megapixels** ($7,340,032\text{ px}$), yielding $0.0\text{ FP/image}$ and $0.0\text{ FP/MP}$ for Candidate v3.

---

## 2. DATASET SPLIT & EVALUATION PROTOCOL RECONCILIATION

The apparent discrepancy between historical Phase 31/32 reports and recent validation audits is fully resolved by distinguishing the evaluation splits and matching criteria:

```
+---------------------------------------------------------------------------------------------------+
|                                 DATASET SPLIT & PROTOCOL COMPARISON                               |
+--------------------------+------------------------------------+-----------------------------------+
| Parameter                | Locked Test Evaluation (Phase 32)  | Validation Evaluation (Recent)    |
+--------------------------+------------------------------------+-----------------------------------+
| Dataset Split            | data/real_with_hard_negatives/test | data/real_with_hard_negatives/val |
| Total Images             | 14 images                          | 21 images                         |
| Total Ground Truth (GT)  | 655 particles                      | 68 particles                      |
| Image Resolution         | 416x416 & 1024x1024                | 416x416 & 1024x1024               |
| Specimen Density         | Highly dense (avg 46.8 ptcl/img)   | Moderate / sparse (3.2 ptcl/img)  |
| Primary Purpose          | Final un-tuned locked release test | Exploratory validation & tuning   |
| Matching Criterion       | IoU >= 0.50 (Rigid class match)    | IoU >= 0.25 (Particle match)      |
| Candidate v3 TP / FP     | TP: 21 | FP: 12 (at tau=0.05)      | TP: 27 | FP: 14 (at tau=0.05)     |
| Candidate v3 Precision   | 63.64%                             | 65.85% (approx 65.9%)             |
| Candidate v3 Recall      | 3.21% (dense overlapping films)    | 39.71% (approx 39.7%)             |
| Candidate v3 Count MAE   | 44.43 particles/image              | 1.38 particles/image              |
| Production Governance    | Quarantined (Untouched since Ph32) | Authorized for inspection         |
+--------------------------+------------------------------------+-----------------------------------+
```

### Forensic Takeaway:
Neither table is erroneous. They report on **two entirely different dataset splits** with vastly different particle densities (46.8 vs 3.2 particles/image). Combining these results into a single table without context would be scientifically misleading.

---

## 3. INDEPENDENT REPRODUCTION OF VALIDATION METRICS

Using `scripts/eval_all_models_confs.py`, the validation metrics on the 21 validation images ($N=68$ GT particles) were independently re-executed at operating thresholds $\tau \in \{0.25, 0.10, 0.05, 0.01\}$:

```
+---------------------------------------------------------------------------------------------------+
|                           INDEPENDENT RE-EXECUTION OF VALIDATION METRICS                          |
+-----------------------+-------+----+-----+----+-----------+--------+---------+--------+-----------+
| Model Checkpoint      | Conf  | TP | FP  | FN | Precision | Recall | F1-Score| MAE    | Blank FP  |
+-----------------------+-------+----+-----+----+-----------+--------+---------+--------+-----------+
| Candidate v3 (Prod)   | 0.25  | 2  | 0   | 66 | 100.0%    | 2.9%   | 0.057   | 3.14   | 0         |
|                       | 0.10  | 14 | 3   | 54 | 82.4%     | 20.6%  | 0.329   | 2.43   | 0         |
|                       | 0.05* | 27 | 14  | 41 | 65.9%     | 39.7%  | 0.495   | 1.38   | 0         |
|                       | 0.01  | 37 | 196 | 31 | 15.9%     | 54.4%  | 0.246   | 7.86   | 7         |
+-----------------------+-------+----+-----+----+-----------+--------+---------+--------+-----------+
| Candidate P2 (GPU-P2) | 0.25  | 25 | 20  | 43 | 55.6%     | 36.8%  | 0.442   | 1.57   | 0         |
|                       | 0.10  | 36 | 119 | 32 | 23.2%     | 52.9%  | 0.323   | 4.43   | 0         |
|                       | 0.05  | 45 | 280 | 23 | 13.8%     | 66.2%  | 0.229   | 12.24  | 2         |
|                       | 0.01  | 58 | 1345| 10 | 4.1%      | 85.3%  | 0.079   | 63.57  | 13        |
+-----------------------+-------+----+-----+----+-----------+--------+---------+--------+-----------+
| Model B (Hard Neg)    | 0.25  | 2  | 0   | 66 | 100.0%    | 2.9%   | 0.057   | 3.14   | 0         |
|                       | 0.10  | 7  | 1   | 61 | 87.5%     | 10.3%  | 0.184   | 2.86   | 0         |
|                       | 0.05  | 10 | 9   | 58 | 52.6%     | 14.7%  | 0.230   | 2.52   | 0         |
|                       | 0.01  | 42 | 281 | 26 | 13.0%     | 61.8%  | 0.215   | 12.14  | 1         |
+-----------------------+-------+----+-----+----+-----------+--------+---------+--------+-----------+
| Model A (Synthetic)   | 0.25  | 0  | 0   | 68 | 0.0%      | 0.0%   | 0.000   | 3.24   | 0         |
|                       | 0.05  | 0  | 0   | 68 | 0.0%      | 0.0%   | 0.000   | 3.24   | 0         |
+-----------------------+-------+----+-----+----+-----------+--------+---------+--------+-----------+
* tau = 0.05 represents Candidate v3's optimal operational operating point on real microscopy.
```

The numbers match the reported figures:
- Candidate v3 @ $\tau = 0.05$: **Precision = 65.9%**, **Recall = 39.7%**, **F1 = 0.495**, **MAE = 1.38**, **Blank FP = 0**.

---

## 4. SCIENTIFIC TERMINOLOGY & ARITHMETIC AUDIT

### 4.1 Correction of False Positive Terminology
In statistical learning and detection theory:
- **False Discovery Proportion (FDP):**
  $$\text{FDP} = \frac{\text{FP}}{\text{TP} + \text{FP}} = 1 - \text{Precision}$$
  For Candidate P2 at $\tau=0.05$: $\text{FDP} = \frac{280}{45 + 280} = \frac{280}{325} = 86.15\% \approx 86.2\%$.
- **False Positive Rate (FPR):**
  $$\text{FPR} = \frac{\text{FP}}{\text{FP} + \text{TN}}$$
  In continuous microscopy imagery, True Negatives (TN) cannot be enumerated because non-particle background is a continuous pixel surface, not discrete items.
- **Correction:** Prior reports loosely referred to $86.2\%$ as a "false positive rate." It is formally and mathematically a **False Discovery Proportion (FDP)**.

### 4.2 Exact Characterization of Blank Membrane Controls
- **Evaluated Specimen Count:** Exactly **7 blank negative control filter images** were evaluated in the validation set (`HN_SMP_0121.png` to `HN_SMP_0157.png`).
- **Surveyed Surface Area:** Each image is $1024\times1024\text{ px}$ ($1.048576\text{ MP}$), providing a cumulative surveyed membrane area of **$7.340\text{ Megapixels}$** ($7,340,032\text{ px}$).
- **False Alarm Rates at $\tau = 0.05$:**
  - Candidate v3: **0 false detections** ($0.0\text{ FP/image}$, $0.0\text{ FP/MP}$).
  - Candidate P2: **2 false detections** ($0.286\text{ FP/image}$, $0.272\text{ FP/MP}$).
- **Scientific Claim Boundary:** The project does not claim "universal 100% specificity." It reports zero false positive alarms across the 7 evaluated blank control membranes ($7.34\text{ MP}$ area).

### 4.3 Definition of YOLO Model Confidence
- YOLO confidence scores ($s = P(\text{object}) \cdot P(\text{class} \mid \text{object})$) are uncalibrated sigmoid-activated model scores. They represent relative network certainty, not true Bayesian posterior probabilities.
- The UI threshold of $\tau < 0.20$ for rendering dashed outlines and `"⚠ UNCERTAIN"` labels is an interactive screening heuristic, not a calibrated Bayes decision boundary.

---

## 5. CONCLUSION

Metric consistency has been reconciled. Candidate v3's performance metrics are reproducible, the statistical definitions of FDP and blank control bounds are formalized, and the evaluation histories of Phase 31, Phase 32, and the real-specimen audit stand aligned.
