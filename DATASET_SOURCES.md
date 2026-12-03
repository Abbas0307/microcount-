# MicroCount AI — Microplastic Dataset Sources & Metrology Catalog

This document details verified publicly available microplastic microscopy datasets investigated for the MicroCount AI training and evaluation pipeline, specifying acquisition modalities, annotation schemes, polymer/morphology classes, and licensing boundaries.

---

## 1. Primary Investigated Datasets

### Dataset 1: Sombsuk et al. — Nile Red Fluorescence Microplastic Dataset
- **Repository:** [`https://github.com/sombsuk/dataset_microplastic`](https://github.com/sombsuk/dataset_microplastic)
- **Domain:** Nile Red fluorescence microscopy ($450\text{--}490\text{ nm}$ excitation / green-red emission)
- **Classes (6 Polymer Types):**
  1. `ABS` (Acrylonitrile butadiene styrene)
  2. `Nylon` (Polyamide)
  3. `PE` (Polyethylene)
  4. `PET` (Polyethylene terephthalate)
  5. `PS` (Polystyrene)
  6. `PVC` (Polyvinyl chloride)
- **Annotation Format:** YOLO bounding boxes (`.txt`), normalized coordinates `[class_id, x_center, y_center, width, height]`
- **License:** Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International (CC BY-NC-ND 4.0)
- **Scientific Utility:** Excellent for chemical polymer classification under controlled Nile Red staining; must NOT be mixed blindly with brightfield imagery because fluorescence emission profiles alter edge contrast.

---

### Dataset 2: MDPI Microplastics Sewage Dataset (MDPI 2673-8929/3/2/16)
- **Article:** *"Microscopic Image Dataset with Segmentation and Detection Labels for Microplastic Analysis in Sewage: Enhancing Research and Environmental Monitoring"* (MDPI *Microplastics* 2024, 3(2), 16; DOI: `10.3390/microplastics3020016`)
- **Domain:** Optical stereomicroscopy of environmental wastewater and sewage effluent filter substrates.
- **Classes:** Morphological classification:
  1. `Fibre` (Filamentous synthetic strands from laundry effluent)
  2. `Fragment` (Angular rigid plastic degradation particles)
  3. `Film` (Thin transparent/semi-translucent sheets)
  4. `Pellet` (Pre-production nurdles and spherical cosmetic beads)
- **Annotation Formats:** COCO JSON instance masks, polygon segmentation, YOLO bounding boxes.
- **License:** Open Access (CC BY 4.0).
- **Scientific Utility:** Direct match for MicroCount AI's core environmental water filter mission. Reflects real-world matrix noise: cellulose fibres, sediment, diatom frustules, and staining artifacts.

---

### Dataset 3: Sukkuea et al. (arsanchai-su / MicroPlasticObjectDetectionDatasets)
- **Repository:** [`https://github.com/arsanchai-su/MicroPlasticObjectDetectionDatasets`](https://github.com/arsanchai-su/MicroPlasticObjectDetectionDatasets) / [`microplastic-detection`](https://github.com/arsanchai-su/microplastic-detection)
- **Domain:** High-resolution optical microscopy on gridded cellulose nitrate and polycarbonate membrane filters ($0.45\text{ µm}$ pore size).
- **Classes:** Morphological microplastic categorisation (`Fibre`, `Fragment`, `Film`, `Bead`).
- **Annotation Format:** YOLOv8 / YOLO-NAS bounding box labels and Roboflow export manifests.
- **License:** Open Academic Use / MIT.
- **Scientific Utility:** High-density particle clusters, overlapping fibres, variable illumination, and true filter mesh background textures.

---

### Dataset 4: PMC13543028 — Deep Learning Benchmark on Filter Substrates
- **Publication:** PubMed Central (PMC13543028) & Environmental Science & Technology literature on Automated Microplastic Enumeration.
- **Domain:** Transmitted and reflected light brightfield microscopy with calibrated micron-per-pixel metadata.
- **Classes:** Binary particle segmentation and morphological aspect-ratio tagging.
- **Scientific Utility:** Provides ground-truth micrometric calibration ($1.2\text{--}4.8\text{ µm/pixel}$) for validating automated Feret diameter algorithms.

---

### Dataset 5: NIH Dataset Catalog (0002975944)
- **Catalog Entry:** NIH National Library of Medicine Dataset Catalog (`0002975944`)
- **Domain:** Microscopic particulate reference imaging of environmental and biological samples.
- **Classes:** Environmental particulates, microplastics, and biological control debris.
- **Scientific Utility:** Invaluable collection of **negative background samples** (organic detritus, sand minerals, diatom shells, clean filter meshes) essential for training low false-positive detectors.

---

## 2. Standardized MicroCount AI Class Ontology

To ensure model generalizability without hallucinating chemical spectra from standard optical microscope images, MicroCount AI standardizes on **morphological classes**:

| Class ID | Class Name | Geometric Criteria | Typical Environmental Source |
| :---: | :--- | :--- | :--- |
| `0` | **Fibre** | Aspect Ratio $> 3.0$, width $< 0.15\text{ mm}$ | Synthetic textile laundry, tire cords, fishing gear |
| `1` | **Fragment** | Aspect Ratio $\le 3.0$, circularity $< 0.80$, angular edges | Bottle breakdown, rigid packaging, caps |
| `2` | **Film** | Low-contrast planar boundary, irregular perimeter | Plastic shopping bags, wrappers, agricultural mulch |
| `3` | **Pellet** | Circularity $\ge 0.82$, smooth spherical/elliptical perimeter | Cosmetic microbeads, industrial nurdles |

---

## 3. Negative Background Control Samples

To enforce the requirement that **MicroCount AI reports zero detections when no microplastics exist**, our training and validation datasets explicitly incorporate negative background sets in `data/background/`:
1. **Clean Filter Membranes:** Virgin $0.45\text{ µm}$ cellulose nitrate and polycarbonate filters.
2. **Organic Plant Detritus & Algae:** Decomposed aquatic cellulose, algae mats, and diatom frustules.
3. **Inorganic Silt & Mineral Dust:** Quartz grains, mica flakes, and atmospheric dust.
4. **Air Bubbles & Optical Aberrations:** Focal ring distortions and edge meniscus artifacts.
