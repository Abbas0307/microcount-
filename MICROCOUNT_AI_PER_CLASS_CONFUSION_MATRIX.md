# MICROCOUNT AI — Per-Class Confusion Matrices & Morphological Evaluation

**Audit Date:** November 8, 2026  
**Auditor:** Senior AI Computer-Vision Researcher & YOLO Specialist  
**Evaluation Dataset:** Independent Validation Split (`data/real/split/val/`)  
- Images: 21  
- Total Reference Annotations: 68 particles  
- Class Distribution: Fragment (54), Pellet (9), Film (5), Fibre (0)  
**Operating Threshold:** $\tau = 0.05$, $\text{IoU} = 0.40$  
**Evaluation Scope:** All four (4) frozen model checkpoints.

---

## 1. Candidate v3 (`microcount_yolo_real_v3_robust.pt`) — Production Reference

### 1.1 Complete $5 \times 5$ Confusion Matrix

*Rows represent Ground Truth (GT); Columns represent Model Predictions.*

| Ground Truth \ Predicted | Pred Fibre | Pred Fragment | Pred Film | Pred Pellet | Background (FN - Missed) | Total GT |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| **GT Fibre** | 0 | 0 | 0 | 0 | 0 | **0** |
| **GT Fragment** | 0 | **21** | 0 | 0 | 33 | **54** |
| **GT Film** | 0 | 0 | **4** | 0 | 1 | **5** |
| **GT Pellet** | 0 | 2 | 0 | **0** | 7 | **9** |
| **Background (FP)** | 0 | 2 | 12 | 0 | — | — |
| **Total Predicted** | **0** | **25** | **16** | **0** | **41** | **68** |

### 1.2 Per-Class Performance Metrics

$$\text{Precision} = \frac{\text{TP}}{\text{TP} + \text{FP}}, \quad \text{Recall} = \frac{\text{TP}}{\text{TP} + \text{FN}}, \quad \text{F}_1 = \frac{2 \cdot \text{Precision} \cdot \text{Recall}}{\text{Precision} + \text{Recall}}$$

| Class Name | True Positives (TP) | False Positives (FP) | False Negatives (FN) | Precision | Recall | $\text{F}_1$-Score |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| **Fibre** | 0 | 0 | 0 | N/A | N/A | 0.0000 |
| **Fragment** | 21 | 4 (2 BG + 2 Pellet) | 33 | **$84.00\%$** | **$38.89\%$** | **0.5316** |
| **Film** | 4 | 12 (12 BG) | 1 | **$25.00\%$** | **$80.00\%$** | **0.3810** |
| **Pellet** | 0 | 0 | 9 | $0.00\%$ | $0.00\%$ | 0.0000 |
| **Macro Average** | — | — | — | $27.25\%$ | $29.72\%$ | **0.2282** |
| **Weighted Average** | — | — | — | $68.53\%$ | $36.76\%$ | **0.4502** |

### 1.3 Key Observations for Candidate v3
1. **Multiclass Capability:** Candidate v3 successfully predicts both **Fragment** (25 predictions) and **Film** (16 predictions).
2. **High Film Recall:** Correctly retrieves 4 out of 5 ground-truth Films ($80.0\%$), but suffers from 12 background false alarms on subtle membrane textures.
3. **High Fragment Precision:** $84.0\%$ of its Fragment predictions are genuine microplastics.
4. **Pellet Blindspot:** Completely misses true Pellets (0 detected as Pellet; 2 misclassified as Fragment; 7 missed as background).

---

## 2. Candidate P2 (`microcount_yolo11n_p2_gpu_trained.pt`) — High-Res Architecture

### 2.1 Complete $5 \times 5$ Confusion Matrix

| Ground Truth \ Predicted | Pred Fibre | Pred Fragment | Pred Film | Pred Pellet | Background (FN - Missed) | Total GT |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| **GT Fibre** | 0 | 0 | 0 | 0 | 0 | **0** |
| **GT Fragment** | 0 | **39** | 0 | 0 | 15 | **54** |
| **GT Film** | 0 | 0 | **0** | 0 | 5 | **5** |
| **GT Pellet** | 0 | 6 | 0 | **0** | 3 | **9** |
| **Background (FP)** | 0 | 280 | 0 | 0 | — | — |
| **Total Predicted** | **0** | **325** | **0** | **0** | **23** | **68** |

### 2.2 Per-Class Performance Metrics

| Class Name | True Positives (TP) | False Positives (FP) | False Negatives (FN) | Precision | Recall | $\text{F}_1$-Score |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| **Fibre** | 0 | 0 | 0 | N/A | N/A | 0.0000 |
| **Fragment** | 39 | 286 (280 BG + 6 Pellet) | 15 | **$12.00\%$** | **$72.22\%$** | **0.2058** |
| **Film** | 0 | 0 | 5 | $0.00\%$ | $0.00\%$ | 0.0000 |
| **Pellet** | 0 | 0 | 9 | $0.00\%$ | $0.00\%$ | 0.0000 |
| **Macro Average** | — | — | — | $3.00\%$ | $18.06\%$ | **0.0515** |
| **Weighted Average** | — | — | — | $9.53\%$ | $57.35\%$ | **0.1634** |

### 2.3 Key Observations for Candidate P2
1. **Total Single-Class Collapse:** Candidate P2 predicted 325 particles across 21 images; **100.0% of all predictions were Fragment**.
2. **Zero Film or Pellet Predictions:** Film and Pellet were completely unpredicted ($0$ instances).
3. **Extreme Background Sensitivity:** 280 false positives generated on membrane pores and illumination gradients, collapsing precision to $12.0\%$.
4. **Conclusion:** Candidate P2 is unfit for autonomous deployment due to single-class collapse.

---

## 3. Model B (`microcount_yolo_hard_negative.pt`) — Hard Negative Model

### 3.1 Complete $5 \times 5$ Confusion Matrix

| Ground Truth \ Predicted | Pred Fibre | Pred Fragment | Pred Film | Pred Pellet | Background (FN - Missed) | Total GT |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| **GT Fibre** | 0 | 0 | 0 | 0 | 0 | **0** |
| **GT Fragment** | 0 | **11** | 0 | 0 | 43 | **54** |
| **GT Film** | 0 | 0 | **0** | 0 | 5 | **5** |
| **GT Pellet** | 0 | 1 | 0 | **0** | 8 | **9** |
| **Background (FP)** | 0 | 7 | 0 | 0 | — | — |
| **Total Predicted** | **0** | **19** | **0** | **0** | **56** | **68** |

### 3.2 Per-Class Performance Metrics

| Class Name | True Positives (TP) | False Positives (FP) | False Negatives (FN) | Precision | Recall | $\text{F}_1$-Score |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| **Fibre** | 0 | 0 | 0 | N/A | N/A | 0.0000 |
| **Fragment** | 11 | 8 (7 BG + 1 Pellet) | 43 | **$57.89\%$** | **$20.37\%$** | **0.3014** |
| **Film** | 0 | 0 | 5 | $0.00\%$ | $0.00\%$ | 0.0000 |
| **Pellet** | 0 | 0 | 9 | $0.00\%$ | $0.00\%$ | 0.0000 |
| **Macro Average** | — | — | — | $14.47\%$ | $5.09\%$ | **0.0754** |
| **Weighted Average** | — | — | — | $45.97\%$ | $16.18\%$ | **0.2394** |

---

## 4. Model A (`microcount_yolo_trained.pt`) — Initial Baseline

- Total Predictions: 0
- Precision: $0.00\%$, Recall: $0.00\%$, $\text{F}_1$-Score: $0.0000$.

---

## 5. Summary Comparison Matrix

| Metric | Candidate v3 (Production) | Candidate P2 | Model B | Model A |
|:---|:---:|:---:|:---:|:---:|
| **Architecture** | YOLO11-Nano (Strides 8, 16, 32) | YOLO11n-P2 (Strides 4, 8, 16, 32) | YOLO11-Nano + Hard Neg | YOLO11-Nano Baseline |
| **Total Predictions** | 41 | 325 | 19 | 0 |
| **Fragment $\text{F}_1$** | **0.5316** | 0.2058 | 0.3014 | 0.0000 |
| **Film $\text{F}_1$** | **0.3810** | 0.0000 | 0.0000 | 0.0000 |
| **Pellet $\text{F}_1$** | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| **Fibre $\text{F}_1$** | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| **Macro $\text{F}_1$** | **0.2282** | 0.0515 | 0.0754 | 0.0000 |
| **Weighted $\text{F}_1$** | **0.4502** | 0.1634 | 0.2394 | 0.0000 |
| **Multiclass Active** | **Yes (Fragment + Film)** | No (100% Fragment) | No (100% Fragment) | No (0 Detections) |

**Conclusion:** Candidate v3 remains the strictly superior model across all multi-class criteria.
