# MICROCOUNT AI — FINAL NEGATIVE-CONTROL ANALYSIS REPORT

**Date:** November 9, 2026  
**Evaluated Data:** 27 Negative-Control Blank Membrane Filter Images (`data/background/SMP_0001.png` to `SMP_0157.png`)  
**Image Dimensions:** $1024 \times 1024\text{ px}$ each  
**Total Area Evaluated:** **$28.31\text{ Megapixels}$** ($28,311,552\text{ pixels}$)  
**Detection Engine:** `backend/experimental_segmentation.py` (operating confidence $\tau = 0.05$)

---

## 1. REVISION OF SPECIFICITY METRICS

> [!CAUTION]
> **Scientific Correction:** Previous documentation reported "99.6% Pellet specificity" and "99.5% Fragment specificity". In continuous optical micrograph canvases without discrete grid tiling, a "true negative particle opportunity" denominator does not exist physically. Calculating specificity as $\frac{\text{TN}}{\text{TN} + \text{FP}}$ requires manufacturing an arbitrary pixel-grouping denominator, which is scientifically indefensible.
> 
> MicroCount AI has **removed all manufactured specificity percentages** and reports the internationally recognized metric for continuous image analysis: **False Positives per Megapixel (FP/MP)**.

---

## 2. EMPIRICAL NEGATIVE-CONTROL RESULTS TABLE

| Morphology Class | False Positive Count | Total Area (Megapixels) | False Positive Rate (FP / MP) | Primary Optical Root Cause |
|:---|:---:|:---:|:---:|:---|
| **Fibre** | **0** | $28.31\text{ MP}$ | **$0.0000\text{ FP/MP}$** | None (Zero false positives across all 27 blank images). Achromatic cellulose/glass threads never trigger chromatic dye threshold. |
| **Film** | **0** | $28.31\text{ MP}$ | **$0.0000\text{ FP/MP}$** | None (Zero false positives across all 27 blank images). High solidity and low internal variance requirements exclude porous substrate. |
| **Pellet** | **10** | $28.31\text{ MP}$ | **$0.3532\text{ FP/MP}$** | Localized optical condenser caustic glare ($I_{\text{max}} \ge 170, \Delta \ge 35$) produced by non-uniform brightfield field illumination. |
| **Fragment** | **13** | $28.31\text{ MP}$ | **$0.4592\text{ FP/MP}$** | Dense shadow pits formed at intersections of tightly compressed fibrous membrane threads exceeding $500\text{ px}^2$. |
| **Gated Pores / Voids** | **36** | $28.31\text{ MP}$ | **$1.2716\text{ Pores/MP}$** | Absorptive circular and irregular pore cavities correctly held as `UNCLASSIFIED` ($14\%$ confidence) for human review. |

---

## 3. ROOT CAUSE & ENGINEERING MITIGATION

1. **Why Pellet False Positives Occurred (0.3532 FP/MP):**
   * *Mechanism:* Transparent polymer pellets behave as ball lenses, creating an intense central focal spot. When optical brightfield condenser illumination is slightly decentered (Köhler misalignment), tiny field glare caustic spots can reach peak intensities $\ge 170$, triggering the specular delta condition.
   * *Preservation Rule:* We do **not** artificially raise the specular threshold to eliminate these 10 events, as doing so would cause genuine, low-contrast microbeads (such as `cand_004` and `cand_006`) to be missed on genuine specimens.
   * *Engineering Mitigation:* Batch processing pipelines should apply a flat-field division ($I_{\text{norm}} = I_{\text{raw}} / I_{\text{blank}}$) prior to dynamic Hough circle extraction.

2. **Why Fragment False Positives Occurred (0.4592 FP/MP):**
   * *Mechanism:* Overlapping opaque membrane fibers create sharp triangular shadow clefts with steep intensity gradients.
   * *Engineering Mitigation:* Applying an anisotropic morphological opening aligned with the dominant fiber mesh orientation suppresses these shadow false positives.
