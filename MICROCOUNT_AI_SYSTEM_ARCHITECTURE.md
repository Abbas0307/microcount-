# MICROCOUNT AI — SYSTEM ARCHITECTURE
## Technical Architecture, 7-Step Analysis Pipeline, Dual-Engine Infrastructure & Data Flow
**Platform:** MicroCount AI  
**Course:** Biology for Engineers  
**Status:** Approved Final System Architecture  

---

## 1. ARCHITECTURAL OVERVIEW

MICROCOUNT AI is built as a high-performance, modular, and scientifically honest client-server system for optical microscopy image analysis. The architecture decouples deep learning inference, classical computer vision processing, and frontend visualization to ensure reproducibility, auditability, and ease of deployment.

```
┌────────────────────────────────────────────────────────────────────────┐
│                        FRONTEND CLIENT (PORT 3000)                     │
│  React 18 + Vite + Tailwind CSS + Three.js / React Three Fiber         │
│  ┌───────────────────────┐  ┌──────────────────────────────────────┐  │
│  │ Editorial Landing     │  │ AI Lab & Results Dashboard           │  │
│  │ - 3D Droplet Scene    │  │ - Live Viewport & Scale Bar Overlays │  │
│  │ - Floating Particles  │  │ - Quality Assessment Badges          │  │
│  │ - Start Analysis CTA  │  │ - Multi-Model & Engine Selector      │  │
│  │ - Section Navigation  │  │ - Human Review & History Drawer      │  │
│  └───────────────────────┘  └──────────────────────────────────────┘  │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │ HTTP / REST (Multipart Form & JSON)
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│                        BACKEND SERVER (PORT 8000)                      │
│  FastAPI (Python 3.14/3.12) + Uvicorn + NumPy + OpenCV + PyTorch/ONNX  │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │ 7-STEP ANALYSIS PIPELINE                                         │  │
│  │ 1. Image Quality Validation (Resolution, Blur, Exposure, OOD)    │  │
│  │ 2. Preprocessing (LAB CLAHE Illumination Equalization)           │  │
│  │ 3. Detection (YOLO11 PyTorch/ONNX vs OpenCV Morphology Baseline) │  │
│  │ 4. Segmentation (Sub-pixel Contours & Connected Components)      │  │
│  │ 5. Classification (Fibre, Fragment, Film, Pellet)                │  │
│  │ 6. Measurement (Feret Dimensions, Aspect Ratio, Sizing Brackets) │  │
│  │ 7. Report Generation (Annotated Base64, CSV, HTML Certificate)   │  │
│  └──────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────┐  ┌───────────────────────────────┐  │
│  │ Model Registry & Dispatch     │  │ Feedback & Annotation Store   │  │
│  │ - Active Baseline Checkpoint  │  │ - Manual Biologist Feedback   │  │
│  │ - Candidate v3 Locked Ref     │  │ - JSONL Review Log Queue      │  │
│  │ - YOLO11n-P2 GPU Research     │  │ - Human Ground Truth Export   │  │
│  │ - Model B High-Recall Ref     │  │ - In-Memory Analysis Cache    │  │
│  └───────────────────────────────┘  └───────────────────────────────┘  │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 2. THE 7-STEP ANALYSIS PIPELINE

The core processing engine is structured into seven strictly separated, linear pipeline stages. Each stage emits structured execution metrics (`duration_ms`, `status`, `details`) enabling granular performance audits.

```
Incoming Image Buffer (PNG / JPG / BMP / WebP, max 25 MB)
  │
  ▼
[Step 1: Image Validation]
  ├── Dimensions Check (Min 400 × 400 px)
  ├── Laplacian Focus Variance (Threshold >= 50.0)
  ├── Exposure & Glare Analysis (Luminance 25–245, Saturation <= 45%)
  ├── Out-of-Distribution Rejection (HSV Saturation Check)
  └── Substrate Contrast, Crowding & Review Flagging
  │
  ▼
[Step 2: Preprocessing]
  ├── BGR to LAB Color Space Conversion
  ├── Contrast Limited Adaptive Histogram Equalization (CLAHE: clip 2.0, grid 8×8 on L-channel)
  └── Illumination Normalization & LAB to BGR Conversion
  │
  ▼
[Step 3: Particle Detection]
  ├── Engine A: Deep Learning (YOLO11 PyTorch / ONNX Runtime)
  └── Engine B: OpenCV Baseline (Adaptive Gaussian Thresholding + Morphological Filters)
  │
  ▼
[Step 4: Segmentation]
  ├── Sub-pixel Contour Extraction (`cv2.findContours` on ROI)
  └── Boundary Delineation & Minimum Area Bounding Box Calculation
  │
  ▼
[Step 5: Particle Classification]
  ├── Class Category Assignment (Fibre, Fragment, Film, Pellet)
  └── Confidence Score Computation & Monotonic Threshold Filtering
  │
  ▼
[Step 6: Measurement & Sizing]
  ├── Feret Length & Width Calculation (Max/Min Caliper Extents)
  ├── Elliptical Area & Perimeter Approximation
  ├── Aspect Ratio & Circularity Metric Formulation
  ├── Physical Conversion (µm, µm², µg) if Calibrated (Scale > 0)
  └── ISO/NOAA Size Fraction Assignment (1–100, 100–300, 300–1000, 1000–5000, >5000 µm)
  │
  ▼
[Step 7: Report Generation & Annotation]
  ├── High-Resolution Visual Overlay Rendering with Bounding Boxes & Badges
  ├── Base64 PNG Image Compression for Web Preview
  ├── Aggregate Statistics Compilation (Mean/Median Length, Total Mass, Class Distribution)
  ├── Analysis Caching in `ANALYSIS_CACHE`
  └── CSV & Printable HTML Laboratory Certificate Export
```

---

## 3. DUAL-ENGINE INFERENCE ARCHITECTURE

To avoid single-model bias and ensure scientific auditability, MICROCOUNT AI operates two completely decoupled detection engines:

### Engine 1: Deep Learning Engine (YOLO11)
- **Framework:** Ultralytics YOLO11 with PyTorch 2.6.0 CUDA acceleration and ONNX Runtime CPU fallback.
- **Input Dimension:** $416 \times 416 \times 3$ normalized tensor.
- **Inference Mode:** Batched or single-frame forward pass with non-maximum suppression (IoU threshold 0.45).
- **Supported Models:**
  - `microcount_yolo_trained`: Production Demonstration Baseline (100 layers, 2.58M params).
  - `microcount_yolo_real_v3_robust`: Candidate v3 Locked Laboratory Reference Standard (Lowest counting MAE: 29.14).
  - `microcount_yolo11n_p2_gpu_trained`: Experimental Research Candidate (120 layers fused, 2.66M params, P2 stride-4 head).
  - `microcount_yolo_hard_negative`: Model B Experimental High-Recall Reference (27.79% recall on locked test set).

### Engine 2: Classical OpenCV Morphometric Baseline
- **Design Philosophy:** Deterministic, rule-based computer vision without learned parameters.
- **Algorithm:**
  1. Grayscale conversion and Gaussian smoothing ($5 \times 5$, $\sigma = 0$).
  2. Adaptive Gaussian thresholding (block size 21, constant subtraction 4).
  3. Morphological opening and closing using an elliptical structuring element ($3 \times 3$).
  4. Contour extraction with area filtering ($12 \le \text{Area} \le 180,000\text{ px}^2$).
  5. Geometric classification:
     - Aspect ratio $\ge 3.0$ $\rightarrow$ **Fibre**
     - Circularity $\ge 0.75$ and Aspect ratio $< 1.3$ $\rightarrow$ **Pellet**
     - Area $\ge 1200\text{ px}^2$ and Circularity $< 0.5$ $\rightarrow$ **Film**
     - Otherwise $\rightarrow$ **Fragment**
  6. Global Non-Maximum Suppression (IoU threshold 0.40) to eliminate redundant nested contours.

---

## 4. SCIENTIFIC MEASUREMENT INTEGRITY SAFEGUARDS

MICROCOUNT AI enforces the following architectural safeguards in `backend/measurement.py`:

```
Input Calibration Parameter: calibration_um_per_px
  │
  ├── If calibration_um_per_px <= 0 OR None:
  │     ├── is_calibrated = False
  │     ├── units = "px"
  │     ├── length_um = None (suppressed)
  │     ├── width_um = None (suppressed)
  │     ├── area_um2 = None (suppressed)
  │     ├── estimated_mass_ug = None (mass calculation blocked)
  │     ├── size_bracket = "uncalibrated"
  │     └── Aggregate statistics report pixel dimensions only
  │
  └── If calibration_um_per_px > 0:
        ├── is_calibrated = True
        ├── units = "µm"
        ├── length_um = feret_length_px * calibration_um_per_px
        ├── width_um = feret_width_px * calibration_um_per_px
        ├── area_um2 = area_px * (calibration_um_per_px ^ 2)
        ├── estimated_volume_um3 = 4/3 * pi * (length_um/2) * (width_um/2)^2
        ├── estimated_mass_ug = volume_cm3 * 1.05 g/cm3 * 10^6
        └── ISO/NOAA size fraction binning (1–100, 100–300, 300–1000, 1000–5000, >5000 µm)
```

### Volumetric Concentration Suppression
- `particles_per_litre` is strictly initialized to `None` with status `"Unavailable: Requires filtration volume (L) and filter area"`.
- Volumetric concentration is never computed or displayed without verified, user-supplied filtration volume and filter effective surface area.

### Spectroscopic Disclaimer Enforcement
Every API response, CSV export, and HTML certificate embeds a mandatory scientific disclaimer:
> **Scientific Notice:** Optical stereomicroscopy and computer vision classification provide morphological screening for suspected microplastics. Chemical confirmation of synthetic polymer identity (e.g. Polyethylene, Polypropylene, PET, Nylon) requires spectroscopic verification via FTIR or Raman spectroscopy per NOAA and ISO 24187 guidelines.

---

## 5. IMAGE QUALITY ASSESSMENT & UNCERTAINTY ESTIMATION

### Image Quality Validator (`backend/preprocessor.py`)
Computes five orthogonal physical image properties:
1. **Focus Score:** Laplacian variance $\sigma^2_L = \text{Var}(\nabla^2 I)$.
2. **Substrate Contrast:** Grayscale standard deviation $\sigma_I$.
3. **Crowding Index:** Edge pixel density via Canny edge filter.
4. **Exposure & Saturation:** Mean luminance and percentage of saturated pixels ($\ge 253$).
5. **Human Review Recommendation:** Assigned whenever focus is marginal ($\sigma^2_L < 80$), contrast is low ($\sigma_I < 22$), glare is detected ($>20\%$ saturated), or crowding is dense ($>25\%$ edge density).

### 4-Tier Uncertainty Engine (`training/uncertainty_and_robustness_engine.py`)
Every detected candidate particle is assigned to one of four uncertainty tiers based on confidence and local Michelson contrast:
- **`HIGHER_CONFIDENCE_CANDIDATE`:** High logit confidence ($\ge 0.25$) and distinct substrate contrast ($\ge 0.08$).
- **`UNCERTAIN_CANDIDATE`:** Intermediate confidence requiring standard biologist verification.
- **`LOW_CONTRAST_REQUIRING_REVIEW`:** Low contrast against substrate ($< 0.05$); boundary delineation requires manual inspection.
- **`POSSIBLE_OPTICAL_ARTIFACT`:** Tiny circular feature ($< 35\text{ px}^2$) with low contrast; scrutinized for membrane pore false alarms.

---

## 6. BACKEND API SPECIFICATION (FASTAPI)

| Endpoint | Method | Input Parameters | Output Response | Description |
| :--- | :---: | :--- | :--- | :--- |
| `/health` | `GET` | None | `{status, service, uptime, models_available}` | Service health & model availability |
| `/api/health` | `GET` | None | `{status, service, uptime, models_available}` | API health check alias |
| `/api/model-info` | `GET` | None | JSON Model Registry | Returns registered models & governance |
| `/api/analyze` | `POST` | `image` (file) or `image_base64`, `calibration_um_per_px`, `confidence_threshold`, `engine`, `model_id` | Full 7-step analysis JSON + Base64 overlay | Primary image analysis endpoint |
| `/api/analysis/{id}` | `GET` | `analysis_id` (path) | Cached analysis result JSON | Retrieves historical analysis by ID |
| `/api/history` | `GET` | `limit` (query, default 20) | Array of recent analysis summaries | Analysis history log |
| `/api/feedback` | `POST` | `FeedbackRequest` (JSON) | `{status, message, record}` | Logs human biologist review |
| `/api/feedback/queue` | `GET` | `limit` (query) | `{statistics, recent_reviews}` | Feedback review queue inspection |
| `/api/report` | `POST` | `{analysis_id, format: "csv" \| "html"}` | CSV attachment or HTML page | Generates laboratory report |

---

## 7. FRONTEND ARCHITECTURE & DESIGN SYSTEM

The frontend is implemented in React 18, Vite, and Tailwind CSS, preserving the approved visual identity:

- **Color Palette:**
  - Background (Midnight Black): `#080B0C`
  - Accent Lime (Primary Active): `#B7F000`
  - Cobalt Blue (Secondary Contrast): `#2457E6`
  - Neutral Borders: `rgba(165, 173, 168, 0.15)`
  - Muted Text: `#A5ADA8`
- **Typography:**
  - Headings: **Sora** (geometric, modern, authoritative)
  - Body Text: **Manrope** (readable, neutral)
  - Technical Data & Badges: **IBM Plex Mono** (scientific, precise)
- **3D Hero Graphics:**
  - Translucent 3D water droplet rendered via Three.js / React Three Fiber.
  - Floating suspended microplastic particles (blue fragments, green fibers).
  - Subtle interactive cursor response and starfield particle background.
- **AI Lab Workspace:**
  - Interactive multi-zoom canvas with draggable scale bar.
  - Real-time particle overlay toggles (bounding boxes, centroids, labels, masks).
  - Human review toolbar (Confirm, Reject, Reclassify, Size Adjustment).
  - Live morphology distribution charts and ISO/NOAA size fraction histogram.

---

## 8. HARDWARE & DEPLOYMENT SPECIFICATIONS

- **Production Inference:** CPU-optimized multi-thread execution via PyTorch and ONNX Runtime (`CPUExecutionProvider`). Latency: 15–45 ms per frame.
- **GPU Training & Acceleration:** NVIDIA GeForce RTX 4050 Laptop GPU (6 GB GDDR6 VRAM, CUDA 12.4, Compute Capability 8.9).
- **Environment Isolation:**
  - Production CLI / Backend: Python 3.14.5
  - GPU Training / ONNX Export: `venv_gpu` (Python 3.12.10, PyTorch 2.6.0+cu124)
  - Frontend: Node.js 20+ / Vite 5
