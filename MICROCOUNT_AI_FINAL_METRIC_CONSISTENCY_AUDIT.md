# MICROCOUNT AI — Final Metric Consistency & Reconciliation Audit

**Document Version:** 2.0.0-audited  
**Audit Date:** November 8, 2026  
**Auditor:** Senior AI Computer-Vision Research Scientist & Mathematical Validation Auditor  
**Scope:** Definitive reconciliation of metric variations across evaluation populations, operational thresholds, and statistical aggregation methods.

---

## 1. Executive Summary & Core Reconciliations

This forensic audit resolves all metric variations and apparent contradictions across project documentation by providing exact mathematical definitions, evaluation populations, and recalculations directly from raw prediction arrays and reference annotations.

$$\begin{array}{|l|c|l|}
\hline
\textbf{Metric Reported} & \textbf{Value} & \textbf{Precise Mathematical Context \& Evaluation Population} \\
\hline
\text{Two-Stage Macro F}_1\text{ (Summary)} & \mathbf{0.8985} & \textbf{Oracle-Crop Active Macro F}_1\text{ on 68 reference ground-truth particle patches.} \\
\text{Two-Stage Macro F}_1\text{ (Standard)} & \mathbf{0.6739} & \textbf{Oracle-Crop 4-Class Macro F}_1\text{ including 0-GT Fibre class.} \\
\text{Two-Stage Macro F}_1\text{ (Benchmark)} & \mathbf{0.1732} & \textbf{Autonomous End-to-End Active Macro F}_1\text{ at }\tau = 0.05\text{ across 21 images.} \\
\text{Balanced YOLO mAP@50} & \mathbf{0.5150} & \textbf{Integral of Precision-Recall Curve}\text{ across all confidence thresholds (0.001 to 1.000).} \\
\text{Balanced YOLO Macro F}_1 & \mathbf{0.0805} & \textbf{Discrete Point Metric}\text{ at single operating threshold }\tau = 0.05. \\
\text{Two-Stage Class-Aware Recall} & \mathbf{14.71\%} & \textbf{Class-Correct Recall: } 10\text{ TP} / 68\text{ Reference GT Particles}. \\
\text{Two-Stage Proposal Recall} & \mathbf{16.18\%} & \textbf{Class-Agnostic Recall: } 11\text{ Matched Boxes} / 68\text{ Reference GT Particles}. \\
\text{Balanced YOLO Proposal Precision} & \mathbf{7.36\%} & \textbf{Class-Agnostic Precision: } 17\text{ Matched Boxes} / 231\text{ Proposals}. \\
\text{Balanced YOLO Class-Aware Precision} & \mathbf{6.93\%} & \textbf{Class-Correct Precision: } 16\text{ Class-Correct TP} / 231\text{ Proposals}. \\
\text{Balanced YOLO Proposal Recall} & \mathbf{25.00\%} & \textbf{Class-Agnostic Recall: } 17\text{ Matched Boxes} / 68\text{ Reference GT Particles}. \\
\text{Balanced YOLO Class-Aware Recall} & \mathbf{23.53\%} & \textbf{Class-Correct Recall: } 16\text{ Class-Correct TP} / 68\text{ Reference GT Particles}. \\
\hline
\end{array}$$

---

## 2. Forensic Reconciliation of Discrepancies

### 2.1 Reconciling Two-Stage Recall: $14.71\%$ vs $14.93\%$
- **The $14.71\%$ Metric:**  
  $$\text{True Class-Aware Micro Recall} = \frac{\text{Class-Correct TP}}{\text{Total Ground-Truth Particles}} = \frac{10}{68} = \mathbf{14.70588\dots\% \approx 14.71\%}$$
- **Why $14.93\%$ Appeared in Initial Evaluation Code:**  
  In `scripts/compare_fair_end_to_end.py`, recall was computed as `tp_tot / (tp_tot + fn_tot)` where `fn_tot` was summed exclusively from the unassigned background column `cm[:4, 4]`. That column contained $57$ completely undetected particles ($47$ Fragment, $1$ Film, $9$ Pellet).  
  However, one ground-truth particle was detected by Stage 1 but misclassified by Stage 2 (`gt_cid = 1, pred_cid = 2`), placing it into `cm[1, 2] = 1` rather than `cm[1, 4]`. Thus `tp_tot + fn_tot` summed to $10 + 57 = 67$ rather than $68$:
  $$\frac{10}{67} = 14.92537\dots\% \approx 14.93\%$$
- **Reconciliation Verdict:** The denominator of 67 omitted the 1 detected-but-misclassified particle. The true, authoritative, support-grounded recall across all 68 ground-truth particles is **$14.71\%$**.

---

### 2.2 Reconciling Balanced YOLO Precision: $7.36\%$ vs $6.93\%$
- **The $7.36\%$ Metric (Class-Agnostic Proposal Precision):**  
  Balanced YOLO produced 231 candidate proposals at $\tau \ge 0.05$. Exactly 17 candidate bounding boxes overlapped with ground-truth particles ($\text{IoU} \ge 0.40$):
  $$\text{Proposal Precision} = \frac{17\text{ Matched Bounding Boxes}}{231\text{ Total Proposals}} = \mathbf{7.359\dots\% \approx 7.36\%}$$
- **The $6.93\%$ Metric (Class-Aware True Positive Precision):**  
  Of those 17 matched bounding boxes, 16 were assigned the correct morphology class ($12$ Fragment, $4$ Film), while 1 Film was misclassified as Fragment. Thus:
  $$\text{Class-Aware Precision} = \frac{16\text{ Class-Correct True Positives}}{231\text{ Total Proposals}} = \mathbf{6.926\dots\% \approx 6.93\%}$$
- **Reconciliation Verdict:** Both figures are mathematically valid: $7.36\%$ evaluates raw particle localization ability, while $6.93\%$ evaluates joint localization and morphology classification.

---

### 2.3 Reconciling Balanced YOLO Recall: $25.00\%$ vs $23.53\%$
- **The $25.00\%$ Metric (Class-Agnostic Proposal Recall):**  
  Of the 68 reference particles, 17 were localized by at least one proposal box ($\text{IoU} \ge 0.40$):
  $$\text{Proposal Recall} = \frac{17\text{ Localized Particles}}{68\text{ Total Particles}} = \mathbf{25.00\%}$$
- **The $23.53\%$ Metric (Class-Aware Recall):**  
  Of the 68 reference particles, exactly 16 were localized AND assigned the correct morphology class:
  $$\text{Class-Aware Recall} = \frac{16\text{ Class-Correct True Positives}}{68\text{ Total Particles}} = \mathbf{23.529\dots\% \approx 23.53\%}$$
- **Reconciliation Verdict:** $25.00\%$ reflects proposal recall; $23.53\%$ reflects class-aware detection recall.

---

### 2.4 Reconciling Candidate v3 and Two-Stage Matching Counts
- **Total Proposals at $\tau \ge 0.05$:** Exactly **41** for both Candidate v3 and the Two-Stage Pipeline (because Two-Stage uses Candidate v3 as its Stage 1 proposal generator).
- **Matched Ground-Truth Particles ($\text{IoU} \ge 0.40$):** Exactly **11 / 68 ($16.18\%$)** for both models.
- **Classification on Matched Proposals:**
  - Candidate v3 classified all 11 matched particles as Fragment ($7$) or Film ($4$), achieving $11/11$ class accuracy on those specific detections.
  - Stage 2 re-evaluated the crops: correctly classified 4 Film and 6 Fragment, but misclassified 1 Fragment as Film (due to low-contrast planar facet), yielding $10/11$ class accuracy ($90.9\%$).

---

## 3. Mathematical Metric Summary Table (Validation Split, $N=21$ Images, 68 GT)

$$\begin{array}{|l|c|c|c|}
\hline
\textbf{Standard Metric} & \textbf{Candidate v3} & \textbf{Balanced YOLO} & \textbf{Two-Stage Pipeline} \\
\hline
\text{Total Proposals (} \tau \ge 0.05\text{)} & 41 & 231 & 41 \\
\text{Raw Matched Proposals (IoU } \ge 0.40\text{)} & 11 & 17 & 11 \\
\text{Raw Proposal Precision (Agnostic)} & \mathbf{26.83\%} & 7.36\% & \mathbf{26.83\%} \\
\text{Raw Proposal Recall (Agnostic)} & 16.18\% & \mathbf{25.00\%} & 16.18\% \\
\text{Class-Correct True Positives (TP)} & \mathbf{11} & 16 & 10 \\
\text{Class-Incorrect False Positives} & \mathbf{0} & 1 & 1 \\
\text{Background False Positives} & \mathbf{30} & 214 & 30 \\
\text{Class-Aware Micro Precision} & \mathbf{26.83\%} & 6.93\% & 24.39\% \\
\text{Class-Aware Micro Recall} & 16.18\% & \mathbf{23.53\%} & 14.71\% \\
\text{Class-Aware Micro F}_1 & \mathbf{0.2018} & 0.1071 & 0.1835 \\
\text{Active Macro F}_1\text{ (Point @ 0.05)} & \mathbf{0.1861} & 0.0805 & 0.1732 \\
\text{Support-Weighted F}_1 & \mathbf{0.1687} & 0.0923 & 0.1505 \\
\text{Oracle-Crop Active Macro F}_1 & \text{N/A} & \text{N/A} & \mathbf{0.8985} \\
\hline
\end{array}$$
