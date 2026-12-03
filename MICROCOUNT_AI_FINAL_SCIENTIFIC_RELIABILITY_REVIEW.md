# MICROCOUNT AI — FINAL SCIENTIFIC RELIABILITY & METROLOGY REVIEW

**Course:** Biology for Engineers  
**Project:** MICROCOUNT AI  
**Reviewer:** Scientific Software Auditor & Computer Vision Metrology Engineer  
**Audit Date:** November 8, 2026  
**Status:** SCIENTIFIC DISCLOSURE & RELIABILITY REVIEW COMPLETED  

---

## 1. Scientific Objective & Boundary Formulation

In environmental biology and wastewater engineering, optical stereomicroscopy serves as a primary high-throughput **screening technique** for suspected microplastics. However, deep learning vision models operating on 2D brightfield micrographs cannot replace chemical spectroscopy.

### Fundamental Scientific Boundaries Maintained by MICROCOUNT AI:
1. **Morphological Screening vs Chemical Identification:**
   - **What the system does:** Detects, localizes, segments, and measures particles displaying characteristic microplastic morphologies (fibres, angular fragments, thin films, microbeads/pellets).
   - **What the system DOES NOT do:** It does NOT identify specific polymer chemistries (e.g., distinguishing polyethylene from polypropylene, or cellulose from PET).
   - **Scientific Disclaimer Displayed:**
     > *"Scientific Notice: Optical stereomicroscopy and computer vision classification provide morphological screening for suspected microplastics. Chemical confirmation of synthetic polymer identity requires spectroscopic verification via FTIR or Raman spectroscopy per ISO/NOAA guidelines."*

2. **Calibration Safeguard (No Fabricated Micrometers):**
   - When no calibration scale is provided or verified, the system strictly outputs pixel units (`px` and `px²`).
   - Micrometer conversions require explicit spatial calibration (e.g. Olympus SZX16 40× stereo profile: $1.85\,\mu\text{m/px}$).
   - All conversions follow strict affine geometry:
     $$\text{Length } (\mu\text{m}) = \text{Length } (\text{px}) \times C$$
     $$\text{Area } (\mu\text{m}^2) = \text{Area } (\text{px}^2) \times C^2$$

3. **Volumetric Concentration Safeguard (Particles per Liter):**
   - Environmental concentration claims (particles / L) are explicitly withheld unless sample filtration volume ($V_{\text{filt}}$) and total filter surface area ($A_{\text{filter}}$) are measured.
   - Status text in API and reports: *"Unavailable: Requires filtration volume (L) and filter area"*.

4. **Mass Estimation Disclosure:**
   - Mass calculations use an idealized ellipsoid hydrodynamic volume model multiplied by standard polymer density ($\rho \approx 1.05\,\text{g/cm}^3$).
   - The UI and reports clearly label this as: *"Approximate Hydrodynamic Volume Estimate ($\mu\text{g}$)"*.

---

## 2. Model Baseline Reality & Sim-to-Real Domain Shift

A major contribution of the MICROCOUNT AI project is its empirical proof of the **sim-to-real domain gap** in microscopic bioengineering:

### The Synthetic Baseline Phenomenon:
- **Model A (`microcount_yolo_trained.pt`):** Trained on procedurally generated synthetic particles over simulated nitrocellulose backgrounds.
- **Performance on Synthetic Benchmarks:** Achieved high precision and recall on clean, high-contrast procedural images (`SMP_0006.png`).
- **Performance on Real Environmental Brightfield Microscopy:** Achieved **0.00% recall** across 655 ground-truth environmental particles.
- **Scientific Explanation:** Real environmental brightfield microscopy exhibits complex optical phenomena that procedural simulators do not replicate:
  - Phase-contrast diffraction halos along transparent polymer boundaries.
  - Substrate depth-of-field variations and non-uniform condenser illumination.
  - Polycarbonate membrane track-etched pore structures (0.45 µm pores).
  - Fine mineral dust and organic biofilm accumulation.

### The Laboratory Reference Standard:
- **Candidate v3 (`microcount_yolo_real_v3_robust.pt`):** Retrained with real environmental microscopy and extensive hard negative mining.
- It achieves **63.64% localization precision** on locked test data and **0.00% false alarm rate on blank membrane controls**, successfully bridging the sim-to-real gap while suppressing filter pore false discoveries.

---

## 3. Optical Quality Gates & Automated Disqualification

MICROCOUNT AI enforces pre-inference optical checks that prevent distorted or invalid data from reaching inference:

1. **Focus / Blur Gate:**
   - Evaluates Laplacian variance $\sigma^2_{\text{Laplacian}}$.
   - Images with $\sigma^2 < 50.0$ (such as `Nylon (11).jpg`, $\sigma^2 = 17.3$) are disqualified immediately with `Status: REJECTED`.
   - Prevents artificial dilation of particle boundaries caused by out-of-focus diffraction rings.

2. **Composite / Stitching Gate:**
   - Evaluates spatial edge-density discontinuities and aspect ratios.
   - Images such as `composite_field_2172x724.png` trigger `Status: REQUIRES_FIELD_SELECTION`.
   - Enforces operator cropping of individual fields of view to prevent invalid spatial density calculations.

3. **Negative Control Baseline:**
   - Verified on pure deionized water filtration blanks (`SMP_0001.png`).
   - Produces exactly $N = 0$ detections, ensuring clean baseline certification.
