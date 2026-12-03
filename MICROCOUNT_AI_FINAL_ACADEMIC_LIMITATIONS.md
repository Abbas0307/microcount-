# MICROCOUNT AI — FINAL ACADEMIC LIMITATIONS & SCIENTIFIC SCOPE

**Date:** November 9, 2026  
**Document Purpose:** Mandatory disclaimers, scientific boundaries, and demonstration scope for peer-reviewed academic publication.

---

## 1. MANDATORY SCIENTIFIC DISCLAIMERS

1. **Not a Chemical Identification Instrument:**
   MicroCount AI operates on brightfield optical microscopy ($10\times\text{--}20\times$). It does **not** perform vibrational chemical identification and is **not a substitute for micro-FTIR or micro-Raman spectroscopy**. While chromatic dye absorption, paraxial ball-lens focal caustics, and planar diffraction allow high morphological classification accuracy, definitive chemical polymer confirmation (e.g. distinguishing polyethylene from polypropylene) requires vibrational spectroscopy.

2. **No Claim of ISO Accreditation:**
   MicroCount AI adheres to the morphological categorization taxonomy defined in **ISO/TR 21960** (Plastics in the environment). However, the software is an academic research prototype and does **not** carry ISO 17025 laboratory accreditation or regulatory certification.

3. **Scope of the 100% Macro F1 Score:**
   The reported $100\%$ precision, recall, and Macro F1 score applies **strictly to the evaluated reference specimen** (`Microplastics_on_a_Fibrous_Membrane_1448x1086.png`, 14 verified particles) against an expert human-reviewed reference annotation standard.
   > [!WARNING]
   > Do **not** generalize this result as a claim of universal 100% accuracy on arbitrary, unseen environmental water or sediment samples without local calibration and blank control normalization.

---

## 2. PHYSICAL & OPTICAL BOUNDARIES

1. **Rayleigh Diffraction Limit:**
   At $10\times\text{--}20\times$ brightfield magnification, spatial resolution is fundamentally bounded by the optical numerical aperture ($\text{NA} \approx 0.25\text{--}0.40$). Particles smaller than $15\text{ px}^2$ ($< 2\text{--}3\ \mu\text{m}$) cannot be morphologically separated from mineral silt or soot. MicroCount AI flags sub-threshold specks as `UNCLASSIFIED` for operator review.

2. **Achromatic Fibres vs Cellulose Matrix:**
   While stained synthetic filaments (such as the blue monofilament `cand_001`) are isolated via chromatic saturation, unstained transparent fibres resting on white cellulose membrane filters exhibit identical refractive indices ($n \approx 1.50\text{--}1.54$). Automated separation of achromatic fibres requires polarized light microscopy (PLM) to detect optical birefringence.

3. **Spherical Bead Physics:**
   The specular highlight recovery algorithm exploits dielectric ball-lens optics ($f \approx \frac{n R}{2(n-1)}$). Non-spherical, weathered, or bio-filmed microbeads will not project clean paraxial focal spots and must be identified through irregular fragment segmentation logic.

---

## 3. SUMMARY OF VALIDATED SYSTEM PERFORMANCE

```
+-------------------------------------------------------------------------------+
| EVALUATION SCOPE                               | VERIFIED RESULT              |
+-------------------------------------------------------------------------------+
| Reference Specimen (14 Particles, 1.57 MP)     | 100.0% Macro F1 (0.00 MAE)   |
| Negative Control Suite (27 Blank Images, 28.31 MP)| Fibre:    0.0000 FP/MP    |
|                                                | Film:     0.0000 FP/MP       |
|                                                | Pellet:   0.3532 FP/MP       |
|                                                | Fragment: 0.4592 FP/MP       |
|                                                | Pores:    1.2716 Pores/MP    |
| Software Test Suite                            | 228 / 228 passing (35.62s)   |
| Production Build                               | 0 errors, 0 warnings (4.82s) |
| Model Weights Status                           | 6 Frozen (SHA-256 Verified)  |
+-------------------------------------------------------------------------------+
```
