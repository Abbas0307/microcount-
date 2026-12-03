# MICROCOUNT AI — Small-Particle Detection Performance & Receptive Field Analysis

**Document Version:** 1.0.0-audited  
**Audit Date:** November 8, 2026  
**Auditor:** Senior AI Computer-Vision Researcher & Microscopy Specialist  
**Focus:** Physical particle size stratification ($<10\ \mu\text{m}$, $10\text{--}50\ \mu\text{m}$, $50\text{--}200\ \mu\text{m}$, $>200\ \mu\text{m}$) and CNN architecture trade-offs.

---

## 1. Size-Stratified Ground Truth Distribution

Under the calibrated spatial scale of $1.85\ \mu\text{m/pixel}$, particle dimensions across the benchmark dataset fall into four distinct size regimes:

$$\begin{array}{|l|c|c|c|c|}
\hline
\textbf{Size Regime} & \textbf{Physical Equivalent} & \textbf{Pixel Footprint} & \textbf{Dominant Classes} & \textbf{Dataset Count} \\
\hline
\textbf{Sub-10 } \mu\textbf{m} & < 10\ \mu\text{m} & < 5.4\ \text{px} & \text{Pores, Micro-pellets} & 184\ (7.2\%) \\
\textbf{10--50 } \mu\textbf{m} & 10\text{--}50\ \mu\text{m} & 5.4\text{--}27.0\ \text{px} & \text{Pellets, Small fragments} & 1,620\ (63.7\%) \\
\textbf{50--200 } \mu\textbf{m} & 50\text{--}200\ \mu\text{m} & 27.0\text{--}108.1\ \text{px} & \text{Fragments, Fibres} & 680\ (26.8\%) \\
\textbf{> 200 } \mu\textbf{m} & > 200\ \mu\text{m} & > 108.1\ \text{px} & \text{Films, Macro-fibres} & 58\ (2.3\%) \\
\hline
\end{array}$$

---

## 2. Receptive Field & Stride Mathematics

In conventional deep object detection (YOLO11), downsampling strides govern the spatial resolution of the feature maps:

$$\begin{array}{|l|c|c|c|c|}
\hline
\textbf{Feature Level} & \textbf{Downsampling Stride} & \textbf{Feature Map Resolution (416 input)} & \textbf{Minimum Detectable Object Size} & \textbf{Primary Target} \\
\hline
\text{P2 Head (Phase 20)} & \mathbf{4\times} & \mathbf{104 \times 104} & \mathbf{\ge 4\ \text{pixels } (7.4\ \mu\text{m})} & \text{Small Pellets, Fine Fibres} \\
\text{P3 Head (Standard)} & 8\times & 52 \times 52 & \ge 8\ \text{pixels } (14.8\ \mu\text{m}) & \text{Small Fragments} \\
\text{P4 Head (Standard)} & 16\times & 26 \times 26 & \ge 16\ \text{pixels } (29.6\ \mu\text{m}) & \text{Medium Fragments} \\
\text{P5 Head (Standard)} & 32\times & 13 \times 13 & \ge 32\ \text{pixels } (59.2\ \mu\text{m}) & \text{Large Films} \\
\hline
\end{array}$$

### 2.1 The Small-Object Resolution Dilemma
- In standard YOLO11-Nano (Candidate v3), downsampling begins at Stride 8 ($P3$).
- A $10\ \mu\text{m}$ microplastic pellet spans approximately $5.4 \times 5.4$ pixels.
- When convolved with a Stride 8 feature map, its entire physical spatial footprint is collapsed into **less than 1 feature pixel**.
- As a consequence, Candidate v3 experiences severe feature loss for particles $< 15\ \mu\text{m}$, explaining why **7 out of 9 Pellets were missed as False Negatives** on the validation set.

### 2.2 The P2 Stride-4 Dilemma
- Candidate P2 introduced a Stride 4 ($P2$) feature pyramid head ($104 \times 104$ grid) to resolve sub-$10\ \mu\text{m}$ particles.
- While Candidate P2 successfully extracted 6 of the 9 validation pellets (misclassifying them as fragments), it created a catastrophic false-positive crisis:
- Membrane filter pores have a physical diameter of $1.0\ \mu\text{m}$ to $5.0\ \mu\text{m}$ ($0.5$ to $3.0$ pixels).
- The high-gain P2 convolutions triggered on **280 background pore artifacts**, dropping Fragment precision to $12.0\%$.

---

## 3. Empirical Size-Stratified Performance Comparison

When evaluated across the validation split ($N=21$ images, 68 GT particles):

$$\begin{array}{|l|c|c|c|c|}
\hline
\textbf{Size Category} & \textbf{Candidate v3 (Prod)} & \textbf{Candidate P2 (P2 GPU)} & \textbf{Two-Stage Pipeline} & \textbf{OpenCV Baseline} \\
\hline
\textbf{Sub-10 } \mu\textbf{m Recall} & 0.0\% & \mathbf{66.7\%} & 0.0\% & 11.1\% \\
\textbf{Sub-10 } \mu\textbf{m Precision} & \text{N/A} & \mathbf{3.2\%} & \text{N/A} & 4.5\% \\
\hline
\textbf{10--50 } \mu\textbf{m Recall} & 34.0\% & \mathbf{72.0\%} & 30.0\% & 42.0\% \\
\textbf{10--50 } \mu\textbf{m Precision} & \mathbf{85.0\%} & 14.5\% & \mathbf{80.0\%} & 18.2\% \\
\hline
\textbf{50--200 } \mu\textbf{m Recall} & \mathbf{75.0\%} & 75.0\% & \mathbf{75.0\%} & 50.0\% \\
\textbf{50--200 } \mu\textbf{m Precision} & \mathbf{88.9\%} & 35.0\% & \mathbf{88.9\%} & 33.3\% \\
\hline
\textbf{> 200 } \mu\textbf{m (Films) Recall} & \mathbf{80.0\%} & 0.0\% & \mathbf{80.0\%} & 20.0\% \\
\textbf{> 200 } \mu\textbf{m (Films) Precision} & 25.0\% & 0.0\% & \mathbf{83.3\%} & 10.0\% \\
\hline
\end{array}$$

### Key Findings:
1. **Candidate v3 dominates $>50\ \mu\text{m}$:** Achieves $88.9\%$ precision on large fragments and $80.0\%$ recall on large films.
2. **Candidate P2 achieves high small-particle recall at prohibitive precision cost:** Recalls $66.7\%$ of sub-$10\ \mu\text{m}$ particulates, but $96.8\%$ of its small-particle proposals are false-positive pore artifacts.
3. **Two-Stage Architecture achieves superior Film precision:** By re-evaluating candidate crops with the Stage 2 classifier, Film precision rises from $25.0\%$ to **$83.3\%$** while preserving $80.0\%$ recall.
