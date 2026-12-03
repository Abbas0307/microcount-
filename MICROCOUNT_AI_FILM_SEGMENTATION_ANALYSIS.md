# MICROCOUNT AI — Translucent Film Segmentation & Edge-Diffraction Analysis

**Document Version:** 1.0.0-research  
**Author:** Senior AI Computer-Vision Research Scientist & Optical Microscopy Specialist  
**Subject:** Morphological and optical investigation of planar translucent microplastic films on fibrous substrates.  
**Date:** November 8, 2026  

---

## 1. Problem Statement: The Translucent Film Detection Paradox

Microplastic films (derived from degraded packaging, bags, and thin agricultural sheeting) exhibit a unique optical signature under brightfield microscopy:
1. **High Optical Transparency:** The central body of a polyethylene or polypropylene film allows $80-95\%$ of transmitted light to pass through. Consequently, the underlying filter membrane pores and fibrous cellulose threads remain visible *through* the interior of the film sheet.
2. **Phase Boundary Diffraction:** Light bends at the film's perimeter due to the refractive index mismatch between polymer ($n \approx 1.50-1.54$) and air ($n \approx 1.00$) or mounting water ($n \approx 1.33$). This creates high-contrast diffraction interference fringes (a bright line adjacent to a dark line).

### The Single-Stage YOLO Failure Mode:
Standard convolutional detectors extract local edge gradients. When presented with a large translucent film ($> 10,000\ \text{px}^2$):
- The detector sees only the sharp diffraction edges as candidate particles.
- The interior sheet has near-zero contrast against the substrate, so the receptive field fails to bridge opposite boundaries.
- **Result:** The single physical film is fragmented into multiple spurious edge detections (e.g. `yolo_005: Fragment 6% [30px]` at one corner and `yolo_001: Film 15%` at another), while the main sheet is missed entirely.

---

## 2. Bilateral Filtering & Diffraction Envelope Fusion

The Experimental Instance Segmentation Engine overcomes this limitation through a dual-channel boundary-and-region fusion algorithm:

```mermaid
flowchart TD
    A["Raw Micrograph ROI\n(1448 x 1086)"] --> B["Bilateral Filter (9x9, sigma=75)\n(Suppresses Pore Texture, Preserves Sheet Edges)"]
    B --> C["Channel 1: Morphological Gradient\n(Extracts Diffraction Edge Envelope)"]
    B --> D["Channel 2: High-Lightness Threshold\n(Extracts Planar Sheet Body)"]
    C --> E["Bitwise-OR Boundary Fusion"]
    D --> E
    E --> F["Morphological Close (25x25 Rect)\n(Fills Interior Micro-Voids)"]
    F --> G["Douglas-Peucker Polygon Approximation\n(Generates Exact Planar Sheet Mask)"]
```

### Algorithmic Steps:
1. **Bilateral Texture Suppression:**  
   Standard Gaussian blurring blurs the sharp diffraction borders of the film. Bilateral filtering replaces each pixel value with a weighted average of nearby pixels based on both spatial distance and radiometric similarity:
   $$I^{\text{filtered}}(x) = \frac{1}{W_p} \sum_{x_i \in \Omega} I(x_i) f_r(\|I(x_i) - I(x)\|) g_s(\|x_i - x\|)$$
   This smooths the high-frequency fibrous membrane pores while preserving the knife-edge film boundary.
2. **Diffraction Envelope Extraction:**  
   Morphological gradient $(I \oplus K) - (I \ominus K)$ isolates the phase diffraction ring around the perimeter.
3. **Internal Hole-Filling:**  
   A large rectangular morphological closing kernel ($25\times 25$) connects opposite diffraction edges across the transparent interior, fusing the sheet into a continuous closed domain.

---

## 3. Empirical Results on User Uploaded Specimen

$$\begin{array}{|l|c|c|c|}
\hline
\textbf{Evaluation Metric} & \textbf{Candidate v3 (BBox)} & \textbf{Balanced YOLO (BBox)} & \textbf{Experimental Segmentation (Mask)} \\
\hline
\textbf{Film Sheet Coverage} & \text{Fragmented (1 corner box)} & \text{Fragmented (16 edge boxes)} & \mathbf{Complete\ Unified\ Sheet\ Mask} \\
\textbf{Detected Instance ID} & \texttt{yolo\_005} & \texttt{yolo\_018 \dots yolo\_034} & \mathbf{seg\_021} \\
\textbf{Predicted Morphology} & \text{Fragment (Misclassified)} & \text{Fragment (Misclassified)} & \mathbf{Film\ (Confidence:\ 88.0\%)} \\
\textbf{Projected Area} & 1,123\ \text{px}^2 & \sum \approx 4,800\ \text{px}^2 & \mathbf{47,257.0\ \text{px}^2} \\
\textbf{Perimeter} & 134.0\ \text{px} & \text{Disjoint fragments} & \mathbf{982.4\ \text{px}} \\
\textbf{Feret Max Length} & 41.0\ \text{px} & \le 55.0\ \text{px} & \mathbf{346.0\ \text{px}} \\
\textbf{Feret Min Width} & 35.0\ \text{px} & \le 38.0\ \text{px} & \mathbf{249.0\ \text{px}} \\
\textbf{Planar Aspect Ratio} & 1.18 & \text{Fragmented} & \mathbf{1.39\ (True\ Planar\ Sheet)} \\
\textbf{Polygon Mask Vertices} & \text{4 (Box)} & \text{4 (Box)} & \mathbf{32\ sub-pixel\ vertices} \\
\hline
\end{array}$$

### Forensic Analysis of the Output:
- **Candidate v3:** Predicted only a single tiny bounding box on the lower-right fold of the film (`yolo_005`), reporting an area of $1,123\ \text{px}^2$ (underestimating true sheet area by **$97.6\%$**).
- **Balanced YOLO:** Generated 16 overlapping small boxes along the bright diffraction edges, misidentifying every single one as a Fragment.
- **Experimental Segmentation:** Delineated the **entire $47,257\ \text{px}^2$ planar sheet** as a unified polygon with 32 boundary vertices, correctly recognizing the sheet morphology and classifying it as **Film** with an aspect ratio of $1.39$.

---

## 4. Scientific Limitation & Operator Guidance

While bilateral gradient fusion successfully captures large transparent films ($> 8,000\ \text{px}^2$), extremely thin film fragments ($< 500\ \text{px}^2$) can be confused with folded membrane pores. Therefore, the system automatically tags film proposals with:
$$\text{Confidence: } 88.0\% \quad\mid\quad \text{Status: } \mathbf{READY\ FOR\ OPERATOR\ REVIEW}$$
Operator confirmation via the AI Lab 1-click confirmation interface certifies that the transparent sheet is human-verified before final reporting.
