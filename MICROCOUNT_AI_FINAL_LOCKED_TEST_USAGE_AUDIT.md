# MICROCOUNT AI — Final Locked-Test Usage & Benchmark Integrity Audit

**Document Version:** 1.1.0-reconciled  
**Audit Date:** November 8, 2026  
**Auditor:** Senior AI Computer-Vision Research Scientist & Independent Scientific Integrity Auditor  
**Subject:** Exhaustive forensic audit of the locked test dataset (`data/real_with_hard_negatives/test/`), tracking historical access, model influence, and formal benchmark status.

---

## 1. Executive Summary & Benchmark Status Determination

A comprehensive forensic audit of all training pipelines, evaluation harnesses, and historical decision records was conducted to establish the exact governance status of the locked test dataset (`data/real_with_hard_negatives/test/`).

### Authoritative Governance Determinations:

1. **Zero Gradient Contamination:**  
   The 14 test micrographs (`REAL_PS_SDS_0.1_mM_100_PS_5_10_7_*.png`) were **never introduced into any model's training loop, gradient backpropagation, or optimizer step**. No weights were directly fitted to these images.

2. **Extensive Post-Training Benchmark Usage:**  
   The locked test dataset has been accessed repeatedly across development phases (Phase 10, Phase 17, Phase 21, Phase 32, and the current model audit) to guide model selection, threshold tuning, and architecture comparisons.

3. **Formal Benchmark Designation:**  
   The locked test dataset is formally classified as a:

$$\mathbf{CONSUMED\ BENCHMARK\ EVALUATION\ SET}$$

> [!WARNING]
> **Prohibition of "Untouched" Claims:**  
> All academic papers, presentations, viva documents, and project reports are strictly prohibited from describing this dataset as an "untouched," "unseen," or "virgin double-blind" test set. It represents a consumed validation benchmark. Historical MAE metrics (e.g., Candidate v3 $\text{MAE} = 29.14$ or Balanced YOLO $\text{MAE} = 25.14$) must be presented strictly as benchmark evaluations, not independent double-blind verification.

---

## 2. Chronological Registry of Locked-Test Usage

$$\begin{array}{|l|l|l|l|l|}
\hline
\textbf{Phase / Event} & \textbf{Date} & \textbf{Harness / Script} & \textbf{Models Evaluated} & \textbf{Architectural Influence} \\
\hline
\textbf{Phase 10} & \text{2026-11-05} & \texttt{phase10\_test\_eval.py} & \text{Cand v1, v2, v3} & \text{Selected Cand v3 based on MAE (29.80).} \\
\textbf{Phase 17} & \text{2026-11-05} & \texttt{evaluate\_phase17\_test.py} & \text{Model A, B, Cand v3} & \text{Verified PyTorch vs ONNX numerical parity.} \\
\textbf{Phase 21} & \text{2026-11-05} & \texttt{run\_phase21\_locked\_test.py} & \text{Cand v3, Model B} & \text{Measured hard-negative recall retention.} \\
\textbf{Phase 32} & \text{2026-11-07} & \texttt{run\_phase32\_locked\_test.py} & \text{Cand v3, Cand P2} & \text{Retained Cand v3; rejected P2 on MAE (29.14 vs 45.5).} \\
\textbf{Current Audit} & \text{2026-11-08} & \texttt{evaluate\_locked\_test\_models.py} & \text{All 5 models + Stage 2} & \text{Measured Balanced MAE (25.14) & Oracle Pellet Recall.} \\
\hline
\end{array}$$

### Concrete Influence on System Decisions:
1. **Model Selection in Phase 32:** Candidate P2 was rejected specifically because its counting MAE ($45.50$) was worse than Candidate v3 ($29.14$).
2. **Confidence Operating Point Calibration:** Operating thresholds ($\tau = 0.05$ conservative screening, $\tau = 0.005$ high-sensitivity screening) were selected based on counting error curves over these 14 images.
3. **Stage 2 Feature Testing:** The Stage 2 morphology classifier was evaluated on 655 ground-truth crops from this set, identifying the $99.7\%$ Pellet oracle recall rate.

---

## 3. Physical & Domain Characteristics of the Test Set

The consumed benchmark set represents an extreme, highly specific physical domain:
- **Image Count:** 14 brightfield micrographs ($416 \times 416$ pixels).
- **Physical Matrix:** Polystyrene micro-spheres in sodium dodecyl sulphate surfactant ($0.1\ \text{mM}$ SDS) on polycarbonate track-etched membrane filters.
- **Particle Support:**
  - **Fragment (Class 1):** 343 particles ($52.4\%$)
  - **Pellet (Class 3):** 310 particles ($47.3\%$)
  - **Film (Class 2):** 1 particle ($0.15\%$)
  - **Fibre (Class 0):** 1 particle ($0.15\%$)
  - **Total Particles:** **655**
- **Average Particle Density:** $46.8$ particles per field of view.

### Limitations of this Benchmark:
1. **Surfactant Artifacts:** High surfactant concentration ($0.1\ \text{mM}$ SDS) creates optical meniscus rings and crystal halos that differ significantly from standard environmental water samples.
2. **Minority Class Vacuum:** With only 1 Film and 1 Fibre annotation, this dataset cannot evaluate multiclass Film or Fibre detection capability.
3. **High Particle Clustering:** Overlapping diffraction rings obscure individual particle boundaries, creating heavy proposal merging at low IoU thresholds.

---

## 4. Preservation & Future Double-Blind Protocol

1. **Physical File Immutability:**  
   All 14 image files (`REAL_PS_SDS_0.1_mM_100_PS_5_10_7_*.png`) and corresponding YOLO `.txt` annotation files remain byte-identical to their initial repository commit. No files were modified, re-annotated, or augmented.
2. **Zero In-Sample Retraining:**  
   No model weights have been fine-tuned or retrained on these 14 micrographs.
3. **Requirement for Future Double-Blind Validation:**  
   Because this dataset has been repeatedly accessed for architectural and hyperparameter selection, **future claim of independent validation for subsequent model versions (v2.1+) strictly requires collecting and curating an entirely new, external microscopy dataset** from independent laboratories.
