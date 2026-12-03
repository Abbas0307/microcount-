# MICROCOUNT AI — PHASE 28: DETECTION FAILURE ANALYSIS

**Document Reference:** `MICROCOUNT_AI_PHASE28_FAILURE_ANALYSIS.md`  
**Phase:** Phase 28 — Advanced AI Detection Accuracy & Inference Optimization  
**Status:** **AUDITED & VERIFIED (PASS)**  
**Date:** November 7, 2026  
**Audited Models:** Candidate v3 (Stride 8/16/32), YOLO11n-P2 GPU (Stride 4/8/16/32), Model B (Hard-Negative), Synthetic Baseline v1  

---

## 1. OBJECTIVE & METHODOLOGY

To understand why genuine microplastic particles are missed or false positives are generated in the AI Lab, an empirical failure analysis was conducted on the authoritative 21 validation images (14 genuine microscopy fields, 7 blank controls, 68 total ground-truth particles).

Every error was categorized into one of five primary failure modes:
1. **Small-Particle Feature Disappearance**
2. **Low Optical Contrast & Attenuation**
3. **Crowded Field & NMS Suppression**
4. **Morphological Class Confusion**
5. **False Positive Genesis (Membrane Pores & Artifacts)**

---

## 2. FAILURE MODE 1: SMALL-PARTICLE FEATURE DISAPPEARANCE

### Mechanism
In standard feature pyramid architectures (YOLO11n standard neck), downsampling occurs rapidly:
- **P3 Head (Stride 8):** For an input of $416 \times 416\text{ px}$, spatial resolution is $52 \times 52$. A particle of $10 \times 10\text{ px}$ occupies only $1.25 \times 1.25$ feature cells.
- **P4 Head (Stride 16):** Spatial resolution is $26 \times 26$. A $10 \times 10\text{ px}$ particle occupies $0.62 \times 0.62$ feature cell.
- **P5 Head (Stride 32):** Spatial resolution is $13 \times 13$. A $10 \times 10\text{ px}$ particle occupies $0.31 \times 0.31$ feature cell.

When convolutional feature extraction downsamples through deep layers, spatial detail and high-frequency edge gradients of $< 16\text{ px}$ particles are averaged out into surrounding background activations.

### Quantitative Validation Evidence

| Model Architecture | Stride Configuration | Small-Particle Recall (< 32 px) | Medium/Large Recall (>= 32 px) | Overall Recall |
| :--- | :--- | :---: | :---: | :---: |
| **Candidate v3** | Stride 8, 16, 32 | **36.7%** (conf=0.005) / **20.4%** (conf=0.05) | 63.2% (conf=0.005) / 52.6% (conf=0.05) | 44.1% / 29.4% |
| **Model B** | Stride 8, 16, 32 | **46.9%** (conf=0.005) / **12.2%** (conf=0.05) | 68.4% (conf=0.005) / 0.0% (conf=0.05) | 52.9% / 8.8% |
| **YOLO11n-P2 GPU** | Stride **4**, 8, 16, 32 | **75.5%** (conf=0.005) / **55.1%** (conf=0.05) | 78.9% (conf=0.005) / 57.9% (conf=0.05) | **76.5% / 55.9%** |

### Finding
The P2 architecture with stride 4 feature head ($104 \times 104$ grid) increases small-particle recall from **36.7% to 75.5%** at conf=0.005 and from **20.4% to 55.1%** at conf=0.05. The primary cause of small-particle misses in production is stride limitation.

---

## 3. FAILURE MODE 2: LOW OPTICAL CONTRAST & BACKGROUND ATTENUATION

### Mechanism
Transparent and translucent polymers (low-density polyethylene films, unpigmented polypropylene fragments) have refractive indices ($n \approx 1.49\text{--}1.52$) close to optical immersion media and surfactant solutions ($n \approx 1.33\text{--}1.38$). Under brightfield illumination, their Michelson contrast:
$$C_M = \frac{|I_{\text{background}} - I_{\text{particle}}|}{I_{\text{background}} + I_{\text{particle}}}$$
frequently falls below $0.06$ (6% contrast).

### Empirical Finding on Image Preprocessing
Experiments with CLAHE (Contrast-Limited Adaptive Histogram Equalization) and Unsharp Masking showed:
- Raw RGB: F1 = **0.3670** (Candidate v3, conf=0.05)
- CLAHE: F1 = **0.2764** (recall dropped from 29.4% to 25.0%, FPs rose from 21 to 38)
- Unsharp Mask: F1 = **0.3390** (FPs rose from 21 to 30)

**Why CLAHE fails in microscopy:** CLAHE amplifies local noise and sharpens the edges of microscopic membrane pores and substrate scratches, causing the model to mistake pores for polymer fragments while distorting the subtle boundary gradients of low-contrast films.

---

## 4. FAILURE MODE 3: CROWDED PARTICLES & NMS SUPPRESSION

### Mechanism
In clustered particle agglomerations, two genuine particles often touch or partially overlap in the 2D projection.
Standard greedy Non-Maximum Suppression (NMS) suppresses any proposal that has an Intersection over Union (IoU) with a higher-scoring detection exceeding the threshold $\theta_{\text{IoU}}$.

### Empirical Findings
- When $\theta_{\text{IoU}} = 0.30$: Overlapping particles are aggressively merged into one bounding box, causing False Negatives and undercounting.
- When $\theta_{\text{IoU}} = 0.60$: Multiple redundant boxes fire on a single elongated fragment, inflating false positives.
- **Optimal Balance:** $\theta_{\text{IoU}} = 0.40\text{--}0.45$ provides the most stable compromise between duplicate suppression and cluster separation.

---

## 5. FAILURE MODE 4: MORPHOLOGICAL CLASS CONFUSION

### Distribution of Classification Errors
Evaluating predictions against ground truth revealed:
1. **Fragment vs. Pellet Confusion:**
   - Small circular fragments ($< 20\text{ px}$) are frequently classified as Pellets (Class 3) because at low pixel resolution, jagged polygonal vertices cannot be distinguished from smooth circular arcs.
2. **Fibre Underrepresentation:**
   - With only 8 training instances across the entire project history, deep learning models rarely predict "Fibre" with $> 0.30$ confidence. Most fibres are either missed or classified as elongated Fragments.
3. **Film Underrepresentation:**
   - Films exhibit diffuse, low-contrast boundaries that are frequently missed entirely or split into multiple fragment proposals.

---

## 6. FAILURE MODE 5: FALSE POSITIVE GENESIS (MEMBRANE PORES)

### Root Cause
Negative control filter membranes (procedural Milli-Q blanks) contain thousands of sub-micron pores. Under brightfield optics with high numerical aperture objectives, diffraction around pore edges creates dark central minima surrounded by bright Airy rings.

### Measured False Positive Rates on 7 Blank Controls

| Model | Operating Conf | Total Blank FPs | Blank FP Rate / Image | Status |
| :--- | :---: | :---: | :---: | :--- |
| **Candidate v3** | 0.001 | 321 | 45.9 | Severe Pore Over-detection |
| **Candidate v3** | 0.005 | 17 | 2.4 | Moderate Pore Sensitivity |
| **Candidate v3** | **0.05** | **0** | **0.0** | **100% Pore Rejection (Certified Blank)** |
| **YOLO11n-P2 GPU** | 0.005 | 23 | 3.3 | Stride-4 Pore Sensitivity |
| **YOLO11n-P2 GPU** | 0.05 | 2 | 0.29 | Trace Pore Firing |
| **YOLO11n-P2 GPU** | **0.20** | **0** | **0.0** | **100% Pore Rejection (Certified Blank)** |
| **Model B** | 0.005 | 5 | 0.71 | Hard-negative suppression working |
| **Model B** | **0.05** | **0** | **0.0** | **100% Pore Rejection (Certified Blank)** |

---

## 7. SUMMARY OF ACTIONABLE FINDINGS

1. **Operating Thresholds Matter More Than Retraining:** Operating Candidate v3 at conf=0.05 or YOLO11n-P2 at conf=0.20 completely eliminates false positives on blank controls ($0.0\text{ FPs}$) while maintaining optimal F1 scores.
2. **Do Not Enable CLAHE or Image Filters:** Raw unmanipulated optical RGB input delivers superior detection and fewer false alarms.
3. **P2 Head Solves Small-Particle Bottleneck:** The P2 architecture delivers over $2.5\times$ higher small-particle recall ($55.1\%$ vs $20.4\%$) compared to standard YOLO.
4. **Morphology Classification Requires Data, Not Code:** Classifying fibres and films requires acquiring genuine microscopy datasets with hundreds of labelled examples.

**Status:** **FAILURE ANALYSIS COMPLETE (PASS)**.
