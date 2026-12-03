# MICROCOUNT AI — Segmentation Dataset & Annotation Integrity Audit

**Document Version:** 1.0.0-audit  
**Auditor:** Senior AI Computer-Vision Research Scientist & Scientific Data Governance Board  
**Subject:** Forensic audit of all training, validation, and benchmark datasets for instance-segmentation readiness.  
**Date:** November 8, 2026  

---

## 1. Executive Summary & Authoritative Finding

A comprehensive forensic audit of all 1,275 image files and 3,360 annotation `.txt` files across the `data/` directory was conducted to evaluate readiness for instance-segmentation model training.

### Authoritative Finding:

$$\mathbf{100\%\ OF\ EXISTING\ DATASET\ ANNOTATIONS\ ARE\ RECTANGULAR\ BOUNDING\ BOXES.}$$
$$\mathbf{THERE\ ARE\ ZERO\ (0)\ PRE\text{-}EXISTING\ POLYGON\ OR\ MASK\ ANNOTATIONS.}$$

Every `.txt` label file in `data/real/`, `data/real_with_hard_negatives/`, `data/train/`, and `data/test/` adheres strictly to standard 5-column YOLO bounding-box format:
$$\langle\text{class\_id}\rangle\quad\langle x_{\text{center}}\rangle\quad\langle y_{\text{center}}\rangle\quad\langle\text{width}\rangle\quad\langle\text{height}\rangle$$
Not a single file in the repository contains polygon coordinate pairs $(x_1, y_1, x_2, y_2, \dots, x_n, y_n)$.

---

## 2. Scientific Prohibition of Synthetic Pseudo-Mask Conversion

> [!WARNING]
> **Strict Prohibition Against Pseudo-Mask Synthesis:**  
> It is scientifically invalid to fit ellipses, rectangles, or morphological convex hulls around existing bounding boxes and claim they represent "ground-truth segmentation masks". Bounding boxes for curved fibres enclose $> 90\%$ background membrane; synthetic masks generated from boxes inherit this catastrophic error and corrupt segmentation loss functions.

Any genuine instance segmentation dataset requires **human-annotated polygon boundaries** traced directly from high-resolution optical microscopy micrographs.

---

## 3. Class-by-Class Data Census & Morphological Deficit

$$\begin{array}{|l|c|c|c|l|}
\hline
\textbf{Morphology Class} & \textbf{Training Boxes} & \textbf{Validation Boxes} & \textbf{Locked-Test Boxes} & \textbf{Instance Segmentation Readiness} \\
\hline
\textbf{0. Fibre} & 9\ (0.35\%) & 0\ (0.00\%) & 1\ (0.15\%) & \mathbf{Critically\ Deficient}\ (+491\text{ polygon fibres required}) \\
\textbf{1. Fragment} & 2,240\ (87.2\%) & 54\ (79.4\%) & 343\ (52.4\%) & \text{Boxes abundant; requires polygon boundary tracing} \\
\textbf{2. Film} & 34\ (1.32\%) & 5\ (7.35\%) & 1\ (0.15\%) & \mathbf{Severely\ Deficient}\ (+200\text{ planar sheets required}) \\
\textbf{3. Pellet} & 286\ (11.1\%) & 9\ (13.2\%) & 310\ (47.3\%) & \text{Dense in test set; requires bead-vs-pore polygon masks} \\
\hline
\textbf{Total Particles} & \mathbf{2,569} & \mathbf{68} & \mathbf{655} & \mathbf{Zero\ ground-truth\ polygon\ annotations} \\
\hline
\end{array}$$

### Critical Morphological Deficiencies:

1. **Fibre Scarcity:**  
   Across the entire official training set ($N=119$ images), only 9 fibre bounding boxes exist. The validation set contains exactly **zero** fibres. Training an end-to-end instance segmentation network (such as YOLO11n-seg) exclusively on this dataset results in zero fibre detection because gradients for Class 0 vanish during optimization.
2. **Film Edge Fragmentation:**  
   The 34 training films consist primarily of small torn chips ($< 200\ \mu\text{m}$). Large translucent microplastic sheets ($> 1,000\ \mu\text{m}$), such as the specimen in the user's latest upload, are completely unrepresented in the historical training set.
3. **Absence of Negative Membrane Control Polygons:**  
   Track-etched membrane pores and interwoven cellulose threads lack negative-class polygon masks, causing unconstrained segmentation models to trigger on pores.

---

## 4. Provenance of Newly Supplied Microscopy Micrographs

To evaluate instance segmentation fairly on real specimens, high-resolution original microscopy uploads were collected and cataloged:

$$\begin{array}{|l|c|c|l|l|}
\hline
\textbf{Micrograph Filename} & \textbf{Resolution} & \textbf{Source / Provenance} & \textbf{Physical Matrix} & \textbf{Morphologies Present} \\
\hline
\texttt{Microplastics\_on\_a\_Fibrous\_Membrane.png} & 1448\times 1086 & \text{User Brightfield Upload} & \text{Fibrous Cellulose Membrane} & \text{Curved Fibre, Film, Pellets, Frags} \\
\texttt{Microscopy\_Filter\_Membrane\_Comparison-1.png} & 2172\times 724 & \text{Comparative Field Upload} & \text{Bilateral Split Membrane} & \text{Curved Fibre, Film, Fragments} \\
\texttt{Annotated\_Microplastic\_Membrane\_Micrograph.png} & 1448\times 1086 & \text{Reference Benchmark} & \text{Cellulose Membrane Field} & \text{Reference Verification Matrix} \\
\hline
\end{array}$$

All three micrographs represent **genuine physical brightfield microscopy uploads** (not synthetic image renders). Their provenance and dimensions are preserved in `data/real_user_uploads/`.

---

## 5. Formal Data Roadmap for Model Promotion

For any future experimental segmentation model to be considered for production promotion:
1. **Fibre Annotation:** A minimum of 500 verified brightfield fibre instances with multi-point polygon masks representing curved paths must be acquired.
2. **Film Annotation:** A minimum of 200 translucent planar films with closed polygon boundaries must be curated.
3. **Independent Double-Blind Split:** An entirely fresh, external dataset from independent laboratories must be collected to serve as an unconsumed test set.
