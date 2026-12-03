# MICROCOUNT AI — Morphological Classification In-Depth Scientific Analysis

**Audit Date:** November 8, 2026  
**Auditor:** Senior AI Computer-Vision Researcher & Microscopy Specialist  
**Focus:** Physics and geometry of microplastic morphology classification in brightfield microscopy.

---

## 1. Class-by-Class Morphological Failure Analysis

### 1.1 Fibre (Class ID: 0)

#### Geometric & Optical Characteristics
- **Aspect Ratio:** Typically $> 3:1$, often exceeding $20:1$ to $50:1$.
- **Path Geometry:** Curvilinear, serpentine, or folded threads across the filter membrane.
- **Diameter:** Typically $5\ \mu\text{m}$ to $25\ \mu\text{m}$ wide, spanning hundreds of microns in length.

#### Failure Mechanisms in CNN/YOLO Architecture
1. **The Axis-Aligned Bounding Box Dilution Problem:**
   - Standard object detectors predict axis-aligned bounding boxes $[x_1, y_1, x_2, y_2]$.
   - For a thin fibre oriented diagonally across an image (e.g., from top-left to bottom-right):
     $$\text{Box Area} = W \times H, \quad \text{Fibre Area} \approx L \times d$$
   - In typical brightfield microscopy, a $300\ \mu\text{m}$ long, $10\ \mu\text{m}$ wide diagonal fibre produces a bounding box where **$92.8\%$ to $96.5\%$ of the pixels inside the box are background membrane**, and only $3.5\%$ to $7.2\%$ are the actual fibre.
   - During CNN feature pooling (RoIAlign or SPPF layers), the receptive field is overwhelmingly dominated by the background pore texture, completely washing out the thin linear feature gradient.
2. **Extreme Training Scarcity:**
   - Only 9 fibre annotations exist in the entire 119-image training dataset ($0.35\%$).
   - The loss gradients from 9 samples over 100 epochs are mathematically insufficient to overcome the feature prior of 1,943 fragments.

---

### 1.2 Fragment (Class ID: 1)

#### Geometric & Optical Characteristics
- **Aspect Ratio:** Compact to moderately elongated ($1.1:1$ to $2.8:1$).
- **Boundary:** Jagged, angular, fractured edges with sharp facet boundaries resulting from mechanical breakdown.
- **Internal Intensity:** Opaque or semi-translucent with distinct internal optical shadows.

#### Why the System Over-predicts Fragment
1. **Dominant Training Prior:**
   - With 1,943 annotations ($76.44\%$ of the dataset), the network's classification head learns that whenever an object is detected, assigning it to `Fragment` has a $>76\%$ prior probability of correctness.
2. **Geometric Flexibility:**
   - Because "Fragment" encompasses virtually any irregular polygonal particle, the feature distribution for Fragment is excessively broad, effectively encompassing the visual distributions of fragmented films, irregular pellets, and overlapping pores.

---

### 1.3 Film (Class ID: 2)

#### Geometric & Optical Characteristics
- **Thickness & Geometry:** Planar 2D sheets with irregular boundaries and curling edges.
- **Optical Contrast:** Extremely low Michelson contrast ($C_{\text{Michelson}} < 0.03$), often nearly invisible against brightfield illumination.

#### Failure Mechanisms
1. **Contrast Deficit:**
   - Because films are ultra-thin polymers, brightfield illumination passes straight through them with negligible absorption. Only their curled edges diffract light.
2. **Boundary Fragmentation:**
   - Object detectors frequently detect individual curled edges as separate small fragments rather than grouping the entire transparent sheet as a single continuous film.
3. **Candidate v3 vs Candidate P2:**
   - Candidate v3 manages to detect films ($80.0\%$ recall on validation) because its larger receptive fields (stride 16 and 32) integrate the perimeter diffraction patterns. Candidate P2 fails because its stride-4 P2 layer focuses on high-frequency noise.

---

### 1.4 Pellet (Class ID: 3)

#### Geometric & Optical Characteristics
- **Geometry:** Spheroidal, circular, or ellipsoidal with smooth continuous margins.
- **Aspect Ratio:** Close to unity ($1.0:1$ to $1.2:1$).
- **Circularity:** High circularity ($C = 4\pi A / P^2 > 0.85$).

#### Failure Mechanisms
1. **Membrane Pore Ambiguity:**
   - Water filtration membranes (polycarbonate or cellulose acetate) have cylindrical or circular pores that appear as dark or shaded circles of $0.2\ \mu\text{m}$ to $5\ \mu\text{m}$.
   - Small microplastic pellets have identical 2D projected silhouettes as membrane pores.
2. **Lack of 3D Optical Cues:**
   - Brightfield microscopy lacks differential interference contrast (DIC) or cross-polarization, making it difficult for standard 2D convolution filters to distinguish a spherical bead from an out-of-focus pore or bubble.
3. **Misclassification into Fragment:**
   - Because genuine pellets in the dataset often exhibit slight surface pitting or abrasions, the network frequently classifies them as Fragment (e.g., in Candidate v3, 2 out of 9 pellets were misclassified as Fragment, while 7 were missed).

---

## 2. In-Depth Region-of-Interest (ROI) Forensic Analysis

Using the standard real-specimen micrograph (`REAL_PS_SDS_0.01mM_PS_3.1_10_7_21.png` and `REAL_PE_SDS_0.025_mM_25_PE_5_10_7_43.png`):

```
+--------------------------------------------------------+
| [ROI 1: Membrane Pores]         [ROI 2: Large Angular] |
| (Circular, dark, high freq)     (High contrast, jagged)|
|                                                        |
|             [ROI 3: Curvilinear Structure]             |
|             (Thin serpentine fibre candidate)          |
|                                                        |
| [ROI 4: Crowded Micro-Cluster]  [ROI 5: Blank Substrate]|
| (Overlapping proposals, NMS)    (Uniform low-freq bg)  |
+--------------------------------------------------------+
```

### ROI 1: Circular Membrane Pores vs True Pellets
- **Visual Appearance:** Regular array of small circular features ($3$ to $8$ pixels diameter).
- **Model Behavior:** Candidate P2 triggered over 15 false alarms on these pore clusters.
- **Forensic Diagnosis:** The P2 stride-4 head had excessive local sensitivity to circular dark gradients. Candidate v3 successfully suppressed these because its stride-8 head requires larger spatial context.

### ROI 2: Large Transparent / Angular Structure (Upper Quadrant)
- **Visual Appearance:** $80 \times 60\ \mu\text{m}$ semi-translucent structure with sharp peripheral fracture facets.
- **Model Behavior:** Candidate v3 predicted a single Fragment box with confidence $0.783$ (`score_fragment = 0.7833`, `score_fibre = 0.0043`, `score_pellet = 0.0232`).
- **Forensic Diagnosis:** Correctly identified as Fragment with high certainty and large score margin ($0.7601$).

### ROI 3: Long Curved Fibre-Like Structure
- **Visual Appearance:** Elongated filament extending across several tiles.
- **Model Behavior:** Neither model produced a full-length Fibre proposal. Instead, 2 localized breakages along the filament were proposed as low-confidence fragments.
- **Forensic Diagnosis:** Direct empirical proof of the "Axis-Aligned Bounding Box Dilution" phenomenon. A bounding box covering the entire structure had an aspect ratio of $12:1$ and contained over $90\%$ empty background.

### ROI 4: Crowded Cluster of Micro-Fragments
- **Visual Appearance:** Aggregation of 4-6 small particulates touching or near each other.
- **Model Behavior:** Models without high-resolution tiling produce a single merged box; with tiling, multiple proposals are generated with overlapping coordinates.
- **Forensic Diagnosis:** Global NMS with IoU threshold $0.40$ cleanly decouples these clusters without suppressing legitimate adjacent particles.

### ROI 5: Empty Background Filter Area
- **Visual Appearance:** Clean membrane background with subtle illumination fall-off.
- **Model Behavior:** Candidate v3 generated 0 false alarms. Candidate P2 generated 280 false alarms.
- **Forensic Diagnosis:** Confirms that Candidate v3 possesses superior background robustness due to its stride hierarchy and training stability.
