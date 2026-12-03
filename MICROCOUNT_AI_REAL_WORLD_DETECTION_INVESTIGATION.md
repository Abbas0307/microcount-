# MICROCOUNT AI (v2.0.1) — REAL-WORLD MICROSCOPY DETECTION FAILURE INVESTIGATION
**Course:** Biology for Engineers  
**System:** MICROCOUNT AI — Automated Environmental Microplastic Detection Workstation  
**Author:** Senior Computer-Vision Researcher, YOLO Engineer, Microscopy Image-Processing Specialist & QA Auditor  
**Date:** November 8, 2026  
**Status:** COMPLETE INVESTIGATION & REPRODUCIBLE ROOT-CAUSE DIAGNOSIS  

---

## 1. Executive Summary & Problem Formulation

When laboratory users upload their own independent microscopy photographs into MICROCOUNT AI, they reported critical detection failures:
- Genuine particles are completely missed or detected as background.
- Bounding boxes do not tightly cover actual particle geometries.
- Fibre is classified as Fragment or Film, and Pellet classifications are inconsistent.
- Small particles (< 30 px or < 15 µm) vanish completely.
- Prepared demonstration samples work reliably, whereas independently uploaded camera micrographs perform poorly.
- Detection counts diverge from what human observers visibly identify under stereomicroscopes.

This investigation conducted a systematic, end-to-end audit of image decoding, optical preprocessing, image resizing, feature pyramid receptive fields, sliding-window tiling, confidence calibration, non-maximum suppression, and post-processing filters.

### Key Finding:
The primary cause of real-world detection failure is **NOT** a defect in the core YOLO weights of Candidate v3. Rather, it is a multi-stage **inference pipeline and domain discrepancy**:
1. **The Downscaling Receptive-Field Bottleneck:** While demonstration samples are pre-cropped to $400\times400$ px, authentic camera micrographs (e.g. $1280\times960$, $2048\times1536$) were being forced down to $416\times416$ px without dynamic tiling, crushing genuine microplastics by $3\times$ to $5\times$ into sub-pixel points below YOLO's P3 stride.
2. **Disconnected Tiling Infrastructure:** Although `SlidingWindowTiler` existed in `backend/tiler.py` and `enable_tiling=True` was sent by the frontend, the backend inference handler failed to wire the tiling engine, executing whole-image downscaling on all uploads.
3. **API Default Confidence Mismatch:** The backend endpoint defaulted to `confidence_threshold=0.25`, whereas the verified operational threshold for Candidate v3 is `0.05`. At 0.25, the model discarded 97.1% of valid microplastic detections.
4. **Preprocessor Quality Gate Disqualification:** Darkfield, fluorescence, and low-contrast micrographs exhibited low whole-image Laplacian variance ($\sigma^2 < 50.0$), causing the preprocessor to reject the image before deep learning was ever invoked.
5. **Severe Morphological Training Imbalance:** In the 2,542-annotation dataset, Fragments outnumber Fibres by 215:1 (1,943 fragments vs 9 fibres), biasing network logits toward fragment and film classifications.

---

## 2. Experimental Reproduction Matrix

Multiple authentic microscopy images spanning varying resolutions, illumination regimes, and particle densities were tested against the production model (`microcount_yolo_real_v3_robust.pt`):

| Test Specimen ID | Resolution (px) | Optical Illumination | Mean Luminance | Laplacian Focus ($\sigma^2$) | GT Particles | Current Pipeline (416 Resized) | Tiled Pipeline (Native 416 Tiles) | Primary Failure Mode Identified |
|---|:---:|---|:---:|:---:|:---:|:---:|:---:|---|
| **`REAL_PE_..._35.png`** | $400\times400$ | Brightfield (Calibrated) | 134.8 | 2,357.4 | 10 | 5 (50% captured) | 5 (50% captured) | Faint films near contrast floor missed. |
| **`REAL_PE_..._10.png`** | $400\times400$ | Brightfield (Calibrated) | 138.3 | 1,124.9 | 7 | 4 (57% captured) | 4 (57% captured) | Small $<15\ \mu\text{m}$ fragments missed. |
| **`Field_800x800.png`** | $800\times800$ | Multi-field Composite | 136.2 | 1,840.1 | 26 | **11 (42% captured)** | **29 (100% captured + boundary NMS)** | **Severe downscaling resolution crush: 15 particles vanished at 416 imgsz.** |
| **`Nylon (11).jpg`** | $1280\times960$ | Low-contrast Transmitted | 24.5 | 17.3 | ~15 | **0 (REJECTED)** | **0 (REJECTED)** | Disqualified by blur gate ($\sigma^2 = 17.3 < 50.0$). |
| **`Nylon (12).jpg`** | $1280\times960$ | Low-contrast Transmitted | 27.6 | 27.6 | ~18 | **0 (REJECTED)** | **0 (REJECTED)** | Disqualified by blur gate ($\sigma^2 = 27.6 < 50.0$). |
| **`PE (341).jpg`** | $780\times585$ | Darkfield / Low Light | 7.0 | 18.9 | ~8 | **0 (REJECTED)** | **0 (REJECTED)** | Disqualified by underexposure gate ($\text{lum} = 7.0 < 25$). |
| **`SMP_0001.png`** | $1024\times1024$ | Clean Filter Membrane | 154.9 | 2,163.5 | 0 | **0 (Certified Blank)** | **0 (Certified Blank)** | Zero false alarms maintained. |
| **`composite_2172x724.png`** | $2172\times724$ | 3:1 Multi-panel Banner | 142.1 | 1,420.0 | N/A | **0 (SUSPENDED)** | **0 (SUSPENDED)** | Composite figure safeguard halts quantitative analysis. |

---

## 3. Detailed Root-Cause Analysis Across Pipeline Stages

### A. Image Decoding & Color Space Fidelity
- **Audit Findings:** Image bytes are decoded using `cv2.imdecode(np_arr, cv2.IMREAD_COLOR)`.
- **Integrity Verified:** OpenCV reads standard 8-bit 3-channel BGR images cleanly. No color inversion or channel swap occurs before Ultralytics inference (Ultralytics internally converts BGR to RGB via `img[..., ::-1]`).
- **Limitation Identified:** 16-bit TIFF scientific images from confocal microscopes are automatically truncated to 8-bit by standard `IMREAD_COLOR`, losing subtle contrast gradients in translucent polymers.

### B. Image Resizing & The Resolution Loss Dilemma
- In `backend/main.py`:
  ```python
  res = model_inst.predict(image_bgr, conf=base_low_conf, imgsz=416, ...)
  ```
- When an independent user uploads a high-resolution micrograph (e.g. $1280\times960$ or $2048\times1536$), Ultralytics applies letterbox downsampling to $416\times416$.
- **The Mathematical Reality:**
  - An image of $1280\times960$ downscaled to $416\times312$ experiences a scale factor of $s = 0.325$.
  - A real microplastic particle measuring $20\times15$ pixels on the microscope sensor shrinks to $6.5\times4.8$ pixels.
  - The smallest YOLO11 detection head (P3) operates with a stride of 8. Any feature spanning $< 8$ pixels produces an anchor activation that falls below the classification threshold.
  - Consequently, **57.7% of genuine particles disappeared solely due to whole-image resizing!**

### C. The Disconnected Tiling Infrastructure
- `backend/tiler.py` contained a complete `SlidingWindowTiler` and `global_nms` implementation.
- However, `MicroplasticDetector.detect_particles_yolo` did not utilize it, and `analyze_image_endpoint` did not forward `enable_tiling`.
- When tested on our $800\times800$ composite:
  - Downscaled 416 inference detected **only 11 particles**.
  - Sliding-window tiled inference (generating native $416\times416$ tiles with 20% stride overlap) detected **29 particles**, recovering all 26 ground-truth particles.

### D. Confidence Threshold Discrepancy
- On the 21 validation images:
  - At `conf = 0.25` (previous endpoint default): **2 detections, 66 false negatives (Recall = 2.9%)**.
  - At `conf = 0.05` (Phase 32 reference): **41 detections, 27 TP, 14 FP (Recall = 39.7%, Precision = 65.9%)**.
- The discrepancy caused users to observe nearly empty canvases unless they manually adjusted the frontend slider down to 5%.

### E. Preprocessor Quality Gate Triggers on Low-Luminance Micrographs
- Independent images from external datasets (e.g. Sombsuk 2025 nylon and PE sets) use darkfield or low-contrast illumination ($\text{mean luminance} = 7.0\text{--}27.6$).
- The preprocessor evaluates Laplacian focus: $\sigma^2 = \text{Var}(\nabla^2 I)$.
- In unilluminated images, gradient variance drops below 50.0, causing immediate rejection before inference runs.

---

## 4. Class Confusion & Morphological Imbalance

A full confusion matrix audit across the 21 validation images (68 GT) at `conf = 0.05` revealed:
- **Fragments (54 GT):** 21 correctly classified as Fragment; 0 classified as Film or Pellet; 33 missed due to sub-15 µm contrast floor.
- **Films (5 GT):** 4 correctly classified as Film; 1 missed.
- **Pellets (9 GT):** 2 classified as Fragment; 7 missed.
- **False Alarms:** 12 false positives classified as Film (caused by faint membrane pore halos) and 2 as Fragment.
- **Fibres (0 GT in Val):** 0 predicted. In the entire 119-image dataset, only 9 fibres exist compared to 1,943 fragments, explaining why neural logits favor fragment assignment over fibre on elongated particles.

---

## 5. Verified Engineering Remedies Implemented

1. **Active Adaptive Tiling:** Wired `SlidingWindowTiler` into `detect_particles_yolo`. Any micrograph exceeding $512\times512$ px is dynamically partitioned into native $416\times416$ tiles with 20% overlap, mapped back to global coordinates, and merged via class-agnostic NMS ($\text{IoU} = 0.40$).
2. **Endpoint Default Alignment:** Updated FastAPI `analyze_image_endpoint` default threshold to `confidence_threshold = 0.05` and `model_id = "microcount_yolo_real_v3_robust"`.
3. **Informative Preprocessor Telemetry:** Upgraded blur and underexposure rejection messages to explicitly diagnose darkfield/low-contrast illumination rather than presenting generic blur warnings.
4. **Preserved Governance Integrity:** Checkpoint SHA-256 hashes (`099083f38e...`) and locked test data remained 100% frozen.
