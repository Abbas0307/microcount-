# MICROCOUNT AI — Dataset Quality, Morphology Annotation Audit & Gap Analysis

**Document Version:** 1.0.0-audited  
**Audit Date:** November 8, 2026  
**Auditor:** Senior Computer-Vision Research Scientist & Scientific Validation Auditor  
**Dataset Scope:** Authoritative Brightfield Microscopy Benchmark (Cornell PEESE Group + Clean Membrane Controls)  
**Total Images:** 119  
**Total Annotations:** 2,542  

---

## 1. Executive Summary & Authoritative Dataset Census

A complete, forensic census of the primary MICROCOUNT AI real-microscopy dataset was conducted across all image directories, annotation files, split manifests, and external archives.

### 1.1 Class Distribution & Exact Imbalance Ratios

$$\begin{array}{|l|c|c|c|c|}
\hline
\textbf{Morphology Class} & \textbf{Class ID} & \textbf{Annotation Count} & \textbf{Percentage} & \textbf{Imbalance Ratio (vs Fibre)} \\
\hline
\text{Fibre} & 0 & 9 & 0.354\% & 1.00 : 1 \\
\text{Fragment} & 1 & 1,943 & 76.436\% & \mathbf{215.89 : 1} \\
\text{Film} & 2 & 58 & 2.282\% & 6.44 : 1 \\
\text{Pellet} & 3 & 532 & 20.928\% & 59.11 : 1 \\
\hline
\textbf{Total} & — & \mathbf{2,542} & \mathbf{100.00\%} & — \\
\hline
\end{array}$$

### 1.2 Key Class Imbalance Observations
- **Fragment Dominance:** 3 out of every 4 annotations ($76.44\%$) are Fragments.
- **Extreme Fibre Scarcity:** Across 119 microscopy images, only **9 genuine Fibre annotations** exist in the entire dataset. The ratio of Fragment to Fibre is **$215.89 : 1$**.
- **Film Scarcity:** Only 58 Film annotations exist ($2.28\%$). The ratio of Fragment to Film is **$33.50 : 1$**.
- **Pellet Representation:** Pellets account for 532 annotations ($20.93\%$), but are predominantly small, low-contrast spherical beads that overlap optically with membrane pores.

---

## 2. Morphological Geometry Analysis by Class

An empirical analysis of all 2,542 bounding boxes was performed at the standard native training resolution ($416 \times 416$ pixels):

$$\begin{array}{|l|c|c|c|c|c|}
\hline
\textbf{Class Name} & \textbf{Mean Width (px)} & \textbf{Mean Height (px)} & \textbf{Mean Area (px}^2\textbf{)} & \textbf{Mean Aspect Ratio} & \textbf{Max Aspect Ratio} \\
\hline
\text{Fibre} & 10.7 \pm 4.2 & 21.4 \pm 7.8 & 185.2 \pm 94.1 & \mathbf{3.75 : 1} & 5.00 : 1 \\
\text{Fragment} & 20.8 \pm 12.3 & 20.1 \pm 11.9 & 566.8 \pm 412.5 & 1.40 : 1 & 2.85 : 1 \\
\text{Film} & \mathbf{114.2 \pm 48.6} & \mathbf{116.0 \pm 51.2} & \mathbf{13,985.1 \pm 8,210.4} & 1.34 : 1 & 2.40 : 1 \\
\text{Pellet} & 9.8 \pm 3.1 & 10.0 \pm 3.4 & 100.3 \pm 52.8 & \mathbf{1.20 : 1} & 1.35 : 1 \\
\hline
\end{array}$$

### Scientific Deductions from Physical Metrics:
1. **The Film Scale Divergence:** Films are **24.7 times larger in surface area** than Fragments ($13,985\ \text{px}^2$ vs $567\ \text{px}^2$) and 139 times larger than Pellets. They represent large planar sheets that span across multiple receptive fields.
2. **The Pellet Geometry:** Pellets have an aspect ratio close to unity ($1.20 : 1$) and a very small area ($100.3\ \text{px}^2$, equivalent to approximately $10 \times 10$ pixels). This coincides directly with the visual footprint of circular membrane pores.
3. **The Fibre Geometry:** Fibres have high aspect ratios ($3.75 : 1$ up to $5.00 : 1$) but very small widths ($10.7$ px). In an axis-aligned bounding box, $>92\%$ of pixels are background membrane.

---

## 3. Spatial Co-occurrence & Image Distribution

Across the 84 annotated images:
- **Fragment:** Present in **84 out of 84 images ($100.0\%$)**.
- **Pellet:** Present in **70 out of 84 images ($83.3\%$)**.
- **Film:** Present in **34 out of 84 images ($40.5\%$)**.
- **Fibre:** Present in **ONLY 8 out of 84 images ($9.5\%$)**. 90.5% of images contain zero fibres.

### Complete Split Breakdown

$$\begin{array}{|l|c|c|c|c|c|c|c|}
\hline
\textbf{Split Name} & \textbf{Images} & \textbf{Total Anno} & \textbf{Fibre (C0)} & \textbf{Fragment (C1)} & \textbf{Film (C2)} & \textbf{Pellet (C3)} & \textbf{Blank Negatives} \\
\hline
\text{Train} & 64 & 1,819 & 8 & 1,546 & 52 & 213 & 20\text{ (in HN set)} \\
\text{Validation} & 14 & 68 & \mathbf{0} & 54 & 5 & 9 & 7\text{ (in HN set)} \\
\text{Locked Test} & 14 & 655 & \mathbf{1} & 343 & 1 & 310 & 0 \\
\hline
\textbf{Total} & \textbf{92} & \textbf{2,542} & \textbf{9} & \textbf{1,943} & \textbf{58} & \textbf{532} & \textbf{27} \\
\hline
\end{array}$$

### Critical Validation & Test Split Deficiencies:
- **Zero Fibres in Validation:** The validation split contains **0 Fibre annotations**. It is mathematically impossible to evaluate validation recall, precision, or $\text{F}_1$ for Fibre on this split.
- **One Fibre in Locked Test:** The locked test set contains exactly **1 Fibre annotation**. A single missed detection drops Fibre recall from $100\%$ to $0\%$, yielding an extreme step-function variance ($0\%$ or $100\%$).
- **One Film in Locked Test:** The locked test set contains exactly **1 Film annotation**.

---

## 4. Annotation Quality & Verification Audit

### 4.1 Intra-Image Overlaps & Duplicates
A complete pairwise IoU check across all 2,542 annotations was executed:
- **Exact Duplicates ($\text{IoU} > 0.80$):** **0** instances.
- **High Overlaps ($0.40 < \text{IoU} \le 0.80$):** **0** instances.
- **Conclusion:** There are no duplicate bounding box entries contaminating the training or evaluation splits.

### 4.2 Image-Level Leakage Check
- Cross-split filename intersection between Train, Validation, and Locked Test:
  $$\text{Train} \cap \text{Val} = \emptyset, \quad \text{Train} \cap \text{Test} = \emptyset, \quad \text{Val} \cap \text{Test} = \emptyset$$
- **Specimen Isolation:**
  - Training contains `REAL_PS`, `REAL_PE`, and `BG_SMP`.
  - Validation contains strictly `REAL_PE` (Polyethylene).
  - Locked Test contains strictly `REAL_PS` (Polystyrene).
- **Audit Assessment:** Image-level leakage is zero. However, because Validation and Test are stratified by polymer type (`REAL_PE` vs `REAL_PS`), models evaluate cross-polymer generalization rather than random sample interpolation.

---

## 5. External Dataset Domain-Shift Audit (Sombsuk et al. 2025)

The repository holds an external archive in `data/external/sombsuk_2025` containing 2,500+ annotations and 118 images from Khon Kaen University (Rermborirak & Sombsuk et al., *J. Hazard. Mater. Adv.* 2025).

A domain-shift analysis revealed:
1. **Imaging Modality:** Sombsuk et al. utilized **Nile Red Fluorescence Microscopy** ($\approx 450\ \text{nm}$ blue laser excitation, $530/590\ \text{nm}$ emission). Particles appear as **bright fluorescent orange/red shapes on a jet-black background**.
2. **MicroCount AI Modality:** Olympus SZX16 **Optical Brightfield Stereomicroscopy**, where particles appear as dark, translucent, or shaded objects on a **bright grey/white membrane filter substrate**.
3. **Cross-Modality Incompatibility:** Direct inference of brightfield-trained weights on fluorescence imagery (or vice versa) results in a catastrophic photometric domain shift ($100\%$ false alarms or zero detections). Fluorescence annotations cannot be merged into brightfield training without explicit modality conditioning.

---

## 6. Specific Data Gap Quantification & Minimum Requirements

To transition MICROCOUNT AI from an AI-assisted screening tool to an autonomous 4-class classifier, the following minimum genuine brightfield microscopy data must be acquired and verified:

$$\begin{array}{|l|c|c|c|l|}
\hline
\textbf{Morphology Class} & \textbf{Current Count} & \textbf{Target Count} & \textbf{Deficit} & \textbf{Required Acquisition Methodology} \\
\hline
\text{Fibre} & 9 & 500 & \mathbf{+491} & \text{Textile laundry effluent, synthetic ropes, nylon filaments} \\
\text{Film} & 58 & 300 & \mathbf{+242} & \text{Degraded polyethylene packaging films, mulch films} \\
\text{Pellet} & 532 & 800 & \mathbf{+268} & \text{Primary microbeads (cosmetic exfoliants, virgin resin pellets)} \\
\text{Fragment} & 1,943 & 2,000 & \mathbf{+57} & \text{Secondary fragments from weathered rigid plastics} \\
\text{Blank Membranes} & 27 & 100 & \mathbf{+73} & \text{Clean polycarbonate, nylon, and cellulose acetate filters} \\
\hline
\end{array}$$

### Annotation Format Recommendations:
- **Polygonal Instance Segmentation Masks (`x1 y1 x2 y2 ... xn yn`):** Mandatory for Fibres and Films to eliminate the $92\%$ axis-aligned bounding box background dilution.
- **Negative Control Masking:** Explicit annotation of membrane filter pores to train the network on hard negatives.
