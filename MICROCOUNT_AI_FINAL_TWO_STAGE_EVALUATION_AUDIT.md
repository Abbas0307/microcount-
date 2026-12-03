# MICROCOUNT AI — Independent Audit of Two-Stage Classifier Evaluation

**Document Version:** 1.0.0-audited  
**Audit Date:** November 8, 2026  
**Auditor:** Senior AI Computer-Vision Research Scientist & Independent Scientific Auditor  
**Subject:** Forensic inspection of crop generation, bounding box origins, and classification evaluation methodology in the Two-Stage Architecture.

---

## 1. Executive Summary & Core Audit Finding

An independent inspection of the Two-Stage Morphology Classification implementation (`scripts/two_stage_pytorch_classifier.py` and `scripts/evaluate_two_stage_pipeline.py`) was conducted to determine the exact origin of cropped image patches used for validation and locked-test evaluation.

### Authoritative Finding:
Stage 2 patch evaluation in `scripts/two_stage_pytorch_classifier.py` was conducted using:

$$\mathbf{OPTION\ A:\ GROUND\text{-}TRUTH\ ANNOTATION\ BOXES\ (ORACLE\ CROPS).}$$

```python
# Code snippet from scripts/two_stage_pytorch_classifier.py (Lines 77-88):
with open(lf) as fp:
    for line in fp:
        parts = line.strip().split()
        cid = int(parts[0])
        bbox = [float(p) for p in parts[1:5]]  # <--- Reference Ground-Truth Box
        feats = extract_patch_features(img, bbox)
        if feats is not None:
            X.append(feats)
            y.append(cid)
```

The high Macro $\text{F}_1$ score of **$0.8985$** ($89.85\%$) and Weighted $\text{F}_1$ of **$0.9405$** ($94.05\%$) represents:

$$\mathbf{ORACLE\text{-}CROP\ CLASSIFICATION\ PERFORMANCE}$$

**Critical Scientific Disclosure:**  
This score measures the theoretical ability of the neural classifier to distinguish morphology **given a perfect, pre-localized ground-truth bounding box with zero background noise and zero localization error**. It **DOES NOT** represent autonomous end-to-end detection and classification from uncropped microscopy images.

---

## 2. Separate Performance Reporting: Oracle-Crops vs AI-Generated Crops

To eliminate ambiguity and prevent scientific misrepresentation, performance is hereby reported separately across both evaluation modes:

### 2.1 Mode 1: Oracle-Crop Performance (Stage 2 Isolated on Reference Ground-Truth Boxes)
- **Evaluation Population:** 68 reference validation particles (54 Fragment, 9 Pellet, 5 Film, 0 Fibre).
- **Localization Error:** $0.0\ \text{px}$ (perfect oracle bounding boxes).
- **Background False Proposals:** $0$.

$$\begin{array}{l|cccc|c}
\textbf{GT \textbackslash\ Pred} & \textbf{Fibre} & \textbf{Fragment} & \textbf{Film} & \textbf{Pellet} & \textbf{Total GT} \\
\hline
\text{Fibre (GT 0)} & 0 & 0 & 0 & 0 & 0 \\
\text{Fragment (GT 54)} & 0 & \mathbf{52} & 1 & 1 & 54 \\
\text{Film (GT 5)} & 0 & 0 & \mathbf{5} & 0 & 5 \\
\text{Pellet (GT 9)} & 0 & 2 & 0 & \mathbf{7} & 9 \\
\hline
\textbf{Total Predicted} & 0 & 54 & 6 & 8 & \mathbf{68} \\
\end{array}$$

- **Oracle Fragment:** Precision: $52/54 = \mathbf{96.3\%}$, Recall: $52/54 = \mathbf{96.3\%}$, $\text{F}_1 = \mathbf{0.9630}$
- **Oracle Film:** Precision: $5/6 = \mathbf{83.3\%}$, Recall: $5/5 = \mathbf{100.0\%}$, $\text{F}_1 = \mathbf{0.9091}$
- **Oracle Pellet:** Precision: $7/8 = \mathbf{87.5\%}$, Recall: $7/9 = \mathbf{77.8\%}$, $\text{F}_1 = \mathbf{0.8235}$
- **Oracle Active Macro $\text{F}_1$ (across active classes):** **$0.8985$**
- **Oracle Support-Weighted $\text{F}_1$:** **$0.9405$**
- **Oracle Micro Accuracy:** $64 / 68 = \mathbf{94.12\%}$

---

### 2.2 Mode 2: Performance on Detected AI Crops (Stage 1 Detected True Positives)
- **Evaluation Population:** 11 candidate proposals that Candidate v3 successfully localized on validation images ($\text{IoU} \ge 0.40$).
- **Classification Accuracy:** **10 out of 11 ($90.9\%$)** correctly classified by Stage 2.
  - Film: 4 out of 4 correct ($100.0\%$).
  - Fragment: 6 out of 7 correct ($85.7\%$), 1 misclassified as Film.

---

### 2.3 Mode 3: Autonomous End-to-End Performance (Full Pipeline @ $\tau = 0.05$)
- **Evaluation Population:** 21 full validation images (68 GT particles + membrane substrate).
- **Stage 1 Proposal Yield:** 41 candidate boxes proposed.
  - 11 matched true particles ($\text{IoU} \ge 0.40$).
  - 30 false positive background proposals (membrane pores and substrate texture).
  - 57 ground-truth particles missed by Stage 1 (False Negatives).

$$\begin{array}{l|cccc|c}
\textbf{GT \textbackslash\ Pred} & \textbf{Fibre} & \textbf{Fragment} & \textbf{Film} & \textbf{Pellet} & \textbf{FN (Missed by Stage 1)} \\
\hline
\text{Fibre (GT 0)} & 0 & 0 & 0 & 0 & 0 \\
\text{Fragment (GT 54)} & 0 & \mathbf{6} & 1 & 0 & 47 \\
\text{Film (GT 5)} & 0 & 0 & \mathbf{4} & 0 & 1 \\
\text{Pellet (GT 9)} & 0 & 0 & 0 & \mathbf{0} & 9 \\
\hline
\text{FP (Background)} & 0 & 17 & 12 & 1 & — \\
\end{array}$$

- **End-to-End Fragment:** Precision: $6/23 = \mathbf{26.1\%}$, Recall: $6/54 = \mathbf{11.1\%}$, $\text{F}_1 = \mathbf{0.1558}$
- **End-to-End Film:** Precision: $4/17 = \mathbf{23.5\%}$, Recall: $4/5 = \mathbf{80.0\%}$, $\text{F}_1 = \mathbf{0.3636}$
- **End-to-End Pellet:** Precision: $0.0\%$, Recall: $0.0\%$, $\text{F}_1 = 0.0000$ (Stage 1 proposed zero Pellet candidates).
- **End-to-End Active Macro $\text{F}_1$:** **$0.1732$**
- **End-to-End Support-Weighted $\text{F}_1$:** **$0.1505$**
- **End-to-End Micro Precision:** $10 / 41 = \mathbf{24.4\%}$
- **End-to-End Micro Recall:** $10 / 68 = \mathbf{14.9\%}$
- **End-to-End Micro $\text{F}_1$:** **$0.1852$**

---

## 3. The Receptive Field & Proposal Bottleneck

The divergence between Oracle Macro $\text{F}_1$ ($0.8985$) and End-to-End Macro $\text{F}_1$ ($0.1732$) is driven by a single structural constraint:

$$\mathbf{Stage\ 2\ cannot\ classify\ particles\ that\ Stage\ 1\ fails\ to\ detect.}$$

1. **The Localization Bottleneck:** Stage 1 (Candidate v3) missed 47 out of 54 Fragments and 9 out of 9 Pellets at $\tau = 0.05$. Because Stage 2 never received these particles, they accumulated as False Negatives.
2. **The Open-Set Background Problem:** Stage 2 was trained exclusively on 4 microplastic classes (Fibre, Fragment, Film, Pellet). When Stage 1 passed 30 background membrane pore proposals to Stage 2, Stage 2 was forced by `softmax` to assign them to one of the 4 classes (17 Fragment, 12 Film, 1 Pellet), creating 30 False Positives.
3. **Scientific Conclusion:** The Two-Stage architecture is highly effective as an interactive **Human-in-the-Loop review assistant** (where a human verifies candidate crops), but cannot operate autonomously without a background-aware reject class and a higher-recall proposal generator.
