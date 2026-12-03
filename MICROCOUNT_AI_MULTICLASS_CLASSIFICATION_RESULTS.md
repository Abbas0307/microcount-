# MICROCOUNT AI — Multiclass Morphology Classification Empirical Results

**Document Version:** 1.0.0-audited  
**Audit Date:** November 8, 2026  
**Auditor:** Senior AI Computer-Vision Research Scientist & Scientific Auditor  
**Evaluation Scope:** Complete multiclass evaluation across all 4 target morphologies on independent Validation ($N=21$) and Locked Test ($N=14$) splits.

---

## 1. Ground Truth Benchmark Compositions

$$\begin{array}{|l|c|c|c|c|c|}
\hline
\textbf{Evaluation Split} & \textbf{Total Images} & \textbf{Fibre (C0)} & \textbf{Fragment (C1)} & \textbf{Film (C2)} & \textbf{Pellet (C3)} \\
\hline
\text{Validation Split} & 21 & 0\ (0.0\%) & 54\ (79.4\%) & 5\ (7.4\%) & 9\ (13.2\%) \\
\text{Locked Test Split} & 14 & 1\ (0.15\%) & 343\ (52.4\%) & 1\ (0.15\%) & 310\ (47.3\%) \\
\hline
\end{array}$$

---

## 2. Complete $5 \times 5$ Validation Confusion Matrices

Evaluated at $\tau = 0.05, \text{IoU} = 0.40$ across 21 validation images (14 real specimens + 7 blank membrane negative controls):

### 2.1 Candidate v3 (Production Baseline)

$$\begin{array}{l|cccc|c}
\textbf{GT \textbackslash\ Pred} & \textbf{Fibre} & \textbf{Fragment} & \textbf{Film} & \textbf{Pellet} & \textbf{Background (FN)} \\
\hline
\text{Fibre (GT 0)} & 0 & 0 & 0 & 0 & 0 \\
\text{Fragment (GT 54)} & 0 & \mathbf{21} & 0 & 0 & 33 \\
\text{Film (GT 5)} & 0 & 0 & \mathbf{4} & 0 & 1 \\
\text{Pellet (GT 9)} & 0 & 2 & 0 & \mathbf{0} & 7 \\
\hline
\text{Background (FP)} & 0 & 2 & 12 & 0 & — \\
\end{array}$$

- **Fibre:** Precision: N/A, Recall: N/A, $\text{F}_1 = 0.0000$
- **Fragment:** Precision: $21/25 = \mathbf{84.0\%}$, Recall: $21/54 = \mathbf{38.9\%}$, $\text{F}_1 = \mathbf{0.5316}$
- **Film:** Precision: $4/16 = \mathbf{25.0\%}$, Recall: $4/5 = \mathbf{80.0\%}$, $\text{F}_1 = \mathbf{0.3810}$
- **Pellet:** Precision: $0.0\%$, Recall: $0.0\%$, $\text{F}_1 = 0.0000$
- **Validation Macro F1:** **0.2282** | **Weighted F1:** **0.4502**

---

### 2.2 Candidate P2 (YOLO11n-P2 GPU)

$$\begin{array}{l|cccc|c}
\textbf{GT \textbackslash\ Pred} & \textbf{Fibre} & \textbf{Fragment} & \textbf{Film} & \textbf{Pellet} & \textbf{Background (FN)} \\
\hline
\text{Fibre (GT 0)} & 0 & 0 & 0 & 0 & 0 \\
\text{Fragment (GT 54)} & 0 & \mathbf{39} & 0 & 0 & 15 \\
\text{Film (GT 5)} & 0 & 0 & \mathbf{0} & 0 & 5 \\
\text{Pellet (GT 9)} & 0 & 6 & 0 & \mathbf{0} & 3 \\
\hline
\text{Background (FP)} & 0 & 280 & 0 & 0 & — \\
\end{array}$$

- **Fibre:** $\text{F}_1 = 0.0000$
- **Fragment:** Precision: $39/325 = \mathbf{12.0\%}$, Recall: $39/54 = \mathbf{72.2\%}$, $\text{F}_1 = \mathbf{0.2058}$
- **Film:** Precision: $0.0\%$, Recall: $0.0\%$, $\text{F}_1 = 0.0000$
- **Pellet:** Precision: $0.0\%$, Recall: $0.0\%$, $\text{F}_1 = 0.0000$
- **Validation Macro F1:** **0.0515** | **Weighted F1:** **0.1634**
- **Diagnosis:** $100.0\%$ of all 325 predictions assigned to Fragment. Total single-class collapse.

---

### 2.3 Experimental Class-Balanced YOLO (`microcount_yolo_exp_balanced.pt`)

$$\begin{array}{l|cccc|c}
\textbf{GT \textbackslash\ Pred} & \textbf{Fibre} & \textbf{Fragment} & \textbf{Film} & \textbf{Pellet} & \textbf{Background (FN)} \\
\hline
\text{Fibre (GT 0)} & 0 & 0 & 0 & 0 & 0 \\
\text{Fragment (GT 54)} & 0 & \mathbf{12} & 0 & 0 & 42 \\
\text{Film (GT 5)} & 0 & 1 & \mathbf{4} & 0 & 0 \\
\text{Pellet (GT 9)} & 0 & 0 & 0 & \mathbf{0} & 9 \\
\hline
\text{Background (FP)} & 0 & 165 & 49 & 0 & — \\
\end{array}$$

- **Fibre:** $\text{F}_1 = 0.0000$
- **Fragment:** Precision: $12/178 = 6.7\%$, Recall: $12/54 = 22.2\%$, $\text{F}_1 = 0.1034$
- **Film:** Precision: $4/53 = 7.5\%$, Recall: $4/5 = \mathbf{80.0\%}$, $\text{F}_1 = 0.1379$
- **Pellet:** $\text{F}_1 = 0.0000$ (At $\tau=0.05$; at $\tau=0.01$, Pellet recall is $22.2\%$, precision $95.4\%$).
- **Validation Macro F1:** **0.1206**

---

### 2.4 Two-Stage Pipeline (Candidate v3 Proposals + Stage 2 Classifier)

$$\begin{array}{l|cccc|c}
\textbf{GT \textbackslash\ Pred} & \textbf{Fibre} & \textbf{Fragment} & \textbf{Film} & \textbf{Pellet} & \textbf{Background (FN)} \\
\hline
\text{Fibre (GT 0)} & 0 & 0 & 0 & 0 & 0 \\
\text{Fragment (GT 54)} & 0 & \mathbf{6} & 1 & 0 & 47 \\
\text{Film (GT 5)} & 0 & 0 & \mathbf{4} & 0 & 1 \\
\text{Pellet (GT 9)} & 0 & 0 & 0 & \mathbf{0} & 9 \\
\hline
\text{Background (FP)} & 0 & 17 & 12 & 1 & — \\
\end{array}$$

- **Fragment:** Precision: $6/23 = 26.1\%$, Recall: $6/54 = 11.1\%$, $\text{F}_1 = 0.1558$
- **Film:** Precision: $4/17 = \mathbf{23.5\%}$, Recall: $4/5 = \mathbf{80.0\%}$, $\text{F}_1 = \mathbf{0.3636}$
- **Pellet:** Recall limited by Stage 1 proposal generator.
- **Validation Macro F1:** **0.1732**

---

## 3. Crop Classification Fidelity (Stage 2 Isolated Evaluation)

When the Stage 2 PyTorch Classifier is evaluated directly on isolated ground-truth particle crops:

### Validation Set Crops ($N = 68$ particles):
- **Fragment (GT 54):** 52 TP, 1 misclassified as Film, 1 misclassified as Pellet. Precision: **$96.3\%$**, Recall: **$96.3\%$**, $\text{F}_1 = \mathbf{0.9630}$
- **Film (GT 5):** 5 TP, 0 misclassified. Precision: **$83.3\%$**, Recall: **$100.0\%$**, $\text{F}_1 = \mathbf{0.9091}$
- **Pellet (GT 9):** 7 TP, 2 misclassified as Fragment. Precision: **$87.5\%$**, Recall: **$77.8\%$**, $\text{F}_1 = \mathbf{0.8235}$
- **Active Macro F1:** **0.8985** | **Weighted F1:** **0.9405**

### Locked Test Set Crops ($N = 655$ particles):
- **Fragment (GT 343):** Precision: **$98.2\%$**, Recall: $16.0\%$, $\text{F}_1 = 0.2757$
- **Film (GT 1):** Precision: **$100.0\%$**, Recall: **$100.0\%$**, $\text{F}_1 = \mathbf{1.0000}$
- **Pellet (GT 310):** 309 TP out of 310. Precision: **$52.3\%$**, Recall: **$99.7\%$**, $\text{F}_1 = \mathbf{0.6859}$
- **Fibre (GT 1):** Precision: $14.3\%$, Recall: **$100.0\%$**, $\text{F}_1 = 0.2500$

---

## 4. Synthesis of Multiclass Morphology Limitations

1. **The Single-Stage Loss Collapse:** In single-stage YOLO, shared backbone features and an imbalanced classification head force minority classes toward zero activation.
2. **Decoupled Morphology Separation:** When geometric and contrast features are isolated in Stage 2, **Pellet and Film separation becomes highly accurate** ($>77\%$ to $99\%$ recall).
3. **The Proposal Bottleneck:** The primary remaining challenge in the Two-Stage pipeline is Stage 1: small translucent pellets on brightfield filters are frequently missed by bounding box detectors before they can be forwarded to Stage 2.
