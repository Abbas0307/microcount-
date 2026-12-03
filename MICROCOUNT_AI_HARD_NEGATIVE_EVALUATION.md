# MICROCOUNT AI — Hard-Negative Evaluation & Optical Artifact Rejection

**Document Version:** 1.0.0-audited  
**Audit Date:** November 8, 2026  
**Auditor:** Senior Computer-Vision Research Scientist & Microscopy QA Auditor  
**Evaluation Scope:** False positive rate quantification on genuine blank membrane controls and unseeded background substrate patches.

---

## 1. Experimental Methodology & Control Population

To prevent false reporting on empty filtration filters, models were evaluated against two dedicated negative control test sets:
1. **Full-Field Blank Membrane Controls ($N = 7$ images):**
   - Source: Standard water-filter blank membranes (`HN_SMP_0121.png` to `HN_SMP_0157.png`) containing realistic membrane pore arrays, illumination fall-off, and surface micro-texture.
   - Total Megapixels Evaluated: $7 \times (416 \times 416) / 10^6 \approx 1.211\ \text{MP}$.
2. **Real Substrate Background Patches ($N = 18$ patches):**
   - Extracted directly from unseeded regions of `REAL_PE` and `REAL_PS` environmental filter runs (`data/real_with_hard_negatives/real_background_patches/`).

---

## 2. Quantitative False Positive Benchmarks

Evaluated at standard operating confidence $\tau = 0.05$:

$$\begin{array}{|l|c|c|c|c|}
\hline
\textbf{Model Evaluated} & \textbf{Total FP (7 Blanks)} & \textbf{FP per Image} & \textbf{FP per Megapixel} & \textbf{Specificity Rating} \\
\hline
\textbf{Candidate v3 (Prod Ref)} & \mathbf{0} & \mathbf{0.00} & \mathbf{0.00} & \textbf{100.0\% Specific} \\
\textbf{Candidate P2 (P2 GPU)} & 2 & 0.29 & 1.65 & 85.7\% Specific \\
\textbf{Model B (Hard Neg)} & \mathbf{0} & \mathbf{0.00} & \mathbf{0.00} & \textbf{100.0\% Specific} \\
\textbf{Model A (Synthetic Proxy)} & \mathbf{0} & \mathbf{0.00} & \mathbf{0.00} & \textbf{100.0\% Specific} \\
\textbf{Exp Balanced YOLO} & 1 & 0.14 & 0.83 & 92.9\% Specific \\
\textbf{Two-Stage Pipeline} & \mathbf{0} & \mathbf{0.00} & \mathbf{0.00} & \textbf{100.0\% Specific} \\
\hline
\end{array}$$

### At Low-Confidence Screening Point ($\tau = 0.01$):

$$\begin{array}{|l|c|c|c|}
\hline
\textbf{Model Evaluated} & \textbf{Total FP (7 Blanks)} & \textbf{FP per Image} & \textbf{FP per Megapixel} \\
\hline
\textbf{Candidate v3} & 1 & 0.14 & 0.83 \\
\textbf{Candidate P2} & 19 & 2.71 & 15.69 \\
\textbf{Exp Balanced YOLO} & 8 & 1.14 & 6.61 \\
\hline
\end{array}$$

---

## 3. Optical Artifact Classification & Rejection Breakdown

### 3.1 Circular Membrane Pores
- **Optical Appearance:** Regular arrays of circular dark apertures ($0.2\ \mu\text{m}$ to $3.0\ \mu\text{m}$ in diameter).
- **Vulnerability:** High-resolution architectures (such as Candidate P2) with stride-4 receptive fields mistake pore perimeters for microplastic pellets.
- **Rejection Mechanism in Candidate v3:** The stride-8 ($P3$) downsampling aggregates local pore regions, averaging them with the surrounding membrane substrate and preventing false triggers.

### 3.2 Uneven Illumination & Optical Vignetting
- **Optical Appearance:** Smooth intensity fall-off from center ($I \approx 220$) to image corners ($I \approx 140$).
- **Vulnerability:** Threshold-based OpenCV segmentation triggers large false boxes across dark image corners.
- **Rejection Mechanism in Deep Models:** Batch normalization and spatial pyramid pooling (SPPF) maintain convolutional invariance across gradual illumination gradients.

### 3.3 Surface Scratches & Substrate Creases
- **Optical Appearance:** High-aspect-ratio linear bright/dark diffraction lines caused by tweezers or filter handling.
- **Vulnerability:** Easily mistaken for synthetic microfibres by aspect-ratio heuristics.
- **Rejection Mechanism:** Convolutional kernels learn the specular diffraction pattern characteristic of membrane indentations versus genuine opaque/translucent polymer filaments.

### 3.4 Camera Noise & Salt-and-Pepper Artifacts
- **Optical Appearance:** Isolated 1-pixel high-frequency spikes.
- **Rejection Mechanism:** Minimum particle Feret diameter thresholding ($Feret \ge 2.0\ \text{px}$) in `backend/main.py` discards sub-pixel electronic sensor noise.

---

## 4. Scientific Governance Conclusion

- **Candidate v3** remains the gold standard for **optical background specificity**, generating **$0.00$ false positives per megapixel** on blank controls.
- **Candidate P2** exhibits unacceptable background hypersensitivity ($1.65\ \text{FP/MP}$ at $\tau=0.05$, surging to $15.69\ \text{FP/MP}$ at $\tau=0.01$).
- **The Two-Stage Pipeline** inherits the zero-FP background rejection of Candidate v3 while delivering enhanced morphology classification on genuine particles.
