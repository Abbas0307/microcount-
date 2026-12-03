# MICROCOUNT AI — FINAL SCIENTIFIC LIMITATIONS & METHODOLOGICAL SCOPE

**Date:** November 9, 2026  
**Document Purpose:** Define technical boundaries, assumptions, and validation scope for peer-reviewed academic demonstration.

---

## 1. SCOPE OF THE 100% BENCHMARK METRIC

1. **Single-Specimen Reference Evaluation:**
   The reported $100\%$ precision, recall, and Macro F1 score was achieved on the primary reference specimen (`Microplastics_on_a_Fibrous_Membrane_1448x1086.png`, 14 verified particles) against an expert human-reviewed reference annotation standard.
   > [!WARNING]
   > This result represents a verified demonstration that the revised segmentation pipeline accurately extracts and separates all genuine microplastic particles on this challenging specimen without false positive pore classifications. **It must NOT be cited as a guarantee of 100% accuracy on arbitrary, unseen, or poorly illuminated field samples.**

2. **Absence of Blind Multi-Laboratory Round-Robin Validation:**
   Because an external multi-laboratory ground truth is not yet integrated into this repository, the ground-truth annotations are classified as **human-reviewed reference annotations** rather than an independent external standard.

---

## 2. PHYSICAL & OPTICAL MICROSCOPY CONSTRAINTS

1. **Sub-Diffraction Particle Detection Limit:**
   Optical microscopy at $10\times\text{--}20\times$ brightfield magnification is subject to the Rayleigh diffraction limit ($d \approx \frac{\lambda}{2 \text{NA}}$). Particles smaller than $15\text{ px}^2$ (roughly $< 2\text{--}3\ \mu\text{m}$) cannot be reliably classified as polymer vs mineral dust without micro-FTIR or micro-Raman vibrational spectroscopy. MicroCount AI deliberately flags sub-threshold ambiguous particles for operator review.

2. **Achromatic Fibres vs Filter Matrix:**
   The primary blue filament (`cand_001`) is isolated using chromatic dye absorption. An unstained, transparent nylon or polyester fibre resting on a white cellulose or glass-fibre membrane filter exhibits optical properties identical to the filter substrate itself. Disentangling achromatic fibres from identical filter threads requires polarized light microscopy (PLM) to detect polymer birefringence.

3. **Spherical Lens Assumptions for Pellet Identification:**
   The specular highlight recovery method assumes that transparent polymer pellets approximate isotropic dielectric spheres, producing paraxial focal spots. Weathered, mechanically abraded, bio-fouled, or flattened pellets will not produce textbook focal caustics, and must be classified via irregular fragment logic or multi-wavelength fluorescence.

4. **Microscope Illumination Quality:**
   As demonstrated in the blank filter benchmark, non-uniform field illumination or Köhler misalignment can induce false-positive pellet highlights ($0.3532\text{ FP/MP}$). MicroCount AI recommends flat-field background normalization prior to automated batch analysis.

---

## 3. SOFTWARE & ARCHITECTURAL INTEGRITY

1. **Component Provenance Integrity:**
   - **Trained Deep Learning (Type A):** Object detection proposals via frozen YOLO models (`microcount_yolo_trained.pt`, `microcount_yolo_real_v1.pt`, etc.).
   - **Classical Computer Vision (Type B):** Polygon contour extraction, medial axis thinning, and distance transform filtering.
   - **Handwritten Metrology (Type C):** Geodesic arc length tracing, cross-sectional thickness, circularity, and specular focal delta.
   - **Human Review (Type D):** Operator confirmation in the Liquid Glass UI.
   These distinct provenances are transparently documented and preserved across all audit files and UI modals.

2. **Model Weight Immutability:**
   All 6 frozen neural network checkpoints remain completely untouched with verified bitwise SHA-256 hashes, ensuring reproducibility across all test suites.
