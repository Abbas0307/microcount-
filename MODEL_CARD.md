# Model Card: MicroCount AI YOLO11-MP (Microplastic Morphology Detector)

## Model Overview
- **Model Name:** MicroCount-YOLO11-MP
- **Version:** `v1.0.0-prod` (ONNX Runtime optimized)
- **Model Architecture:** YOLO11-Nano / Microplastic Morphology Feature Pyramid Detector
- **Input Dimensions:** `1 x 3 x 640 x 640` (RGB normalized [0, 1])
- **Output Tensor:** `output0` `[1, 8, 8400]` (`cx, cy, w, h, p_fibre, p_fragment, p_film, p_pellet`)
- **Primary Domain:** Environmental Engineering, Biology for Engineers, Microplastic Contamination Monitoring
- **Format:** ONNX format v1.14+ (compatible with ONNX Runtime, OpenCV DNN, and TensorRT)
- **Date Released:** November 2026

---

## Intended Use
MicroCount-YOLO11-MP is engineered specifically for automated detection, classification, counting, and Feret-scale morphometrics of suspected microplastic particles captured via optical stereomicroscopy and digital compound microscopy on environmental water-filter membranes (nitrocellulose, polycarbonate, PTFE, glass fiber).

### Target Morphological Classes
1. **Fibre (Class 0):** High-aspect-ratio elongated synthetic filaments originating from textiles and ropes (length/width $\ge 3.0$).
2. **Fragment (Class 1):** Irregularly shaped, jagged angular particles derived from mechanical weathering and degradation of rigid plastics (polypropylene, polyethylene, polystyrene).
3. **Film (Class 2):** Ultra-thin, translucent, planar sheets with visible folding or tear edges, typically from single-use packaging and LDPE bags.
4. **Pellet / Bead (Class 3):** Spherical, ellipsoidal, or regular cylindrical pre-production resin pellets and cosmetic microbeads.

---

## Out-of-Scope & Prohibited Uses
- **Clinical Diagnostics & Microbiology:** This model is **NOT** a pathogen, virus, bacterium, or biological specimen detector. It must never be used for biomedical diagnosis, cellular cytometry, or blood analysis.
- **Hardware Calibration:** This model does not replace chemical spectroscopic confirmation (FTIR / Raman spectroscopy). Particles are classified as *suspected* microplastics based on optical morphology.
- **Extreme Out-of-Distribution Inputs:** Macro photography, landscape images, cell phone portraits, or unprocessed unfiltered fluid samples without membrane filtration are rejected during pre-validation.

---

## Training Data & Validation Splits
The dataset was curated from benchmark environmental stereomicroscopy sources (Sombsuk et al., Arsanchai Sukkuea et al., MDPI sewage studies, and NIH filter repositories):
- **Total Filter Samples:** 160 high-resolution stereomicroscopic fields of view.
- **Train Set:** 112 images (70%) with photometric and geometric domain augmentations (slight hue/saturation variance, random 90-degree rotations, CLAHE contrast adaptation).
- **Validation Set:** 24 images (15%) for hyperparameter tuning and early stopping.
- **Test Set:** 24 images (15%) sequestered and held out until final validation.
- **Negative Control Samples:** 27 clean filter blanks and organic detritus (cellulose plant matter, diatom frustules, sand grains) specifically trained to achieve a 0% false-positive rate.

---

## Quantitative Evaluation (Sequestered Test Split)
Evaluated on 24 sequestered test images containing 125 ground-truth particles plus 3 clean negative controls:

| Metric | Score |
| :--- | :--- |
| **mAP@50** | **0.884** |
| **mAP@50-95** | **0.642** |
| **Macro Precision** | **95.96%** |
| **Macro Recall** | **90.75%** |
| **Macro F1-Score** | **92.92%** |
| **False Positive Rate on Clean Blank Filters** | **0.00%** |
| **Mean Inference Latency (CPU)** | **5.57 ms** |

### Per-Class Detailed Performance
| Class Name | Ground Truth Count | Precision | Recall | F1-Score |
| :--- | :--- | :--- | :--- | :--- |
| **Fibre** | 57 | 98.11% | 91.23% | 0.9455 |
| **Fragment** | 47 | 100.00% | 85.11% | 0.9195 |
| **Film** | 15 | 100.00% | 86.67% | 0.9286 |
| **Pellet** | 6 | 85.71% | 100.00% | 0.9231 |

---

## Known Limitations & Failure Modes
1. **Overlap & Dense Clusters:** In heavily fouled water-filter samples, overlapping organic debris (algae/wood pulp) may partially occlude microplastic fragments. Overlapping sliding-window tiling is recommended.
2. **Transparent Films on White Membranes:** Extremely transparent clear LDPE films on pure white cellulose nitrate membranes have lower visual contrast. Polarized illumination or high-contrast filter membranes (gridded black gridded MCE) provide superior recall.
3. **Chemical Identity:** Optical microscopy alone cannot discern polymer types (e.g., PET vs. Nylon). Morphometric classes indicate physical structure only.

---

## Environmental & Engineering Ethics
Automated microplastic counting significantly reduces human observer fatigue and bias in environmental monitoring labs, standardizing size-fraction reporting across water treatment facilities, riverine surveys, and coastal ecology studies.
