# MICROCOUNT AI — USER GUIDE
## Comprehensive User Manual & Operational Reference
**Platform:** MicroCount AI  
**Course:** Biology for Engineers  
**Software Version:** 1.1.0  
**Status:** Official Release Guide  

---

## 1. INTRODUCTION TO MICROCOUNT AI

Welcome to **MICROCOUNT AI**, an AI-assisted optical microscopy analysis platform designed for environmental water monitoring and microplastic particle enumeration.

MICROCOUNT AI provides an automated, reproducible alternative to manual visual counting under stereomicroscopes. By pairing deep learning object detection with deterministic computer vision baselines, the platform detects, sizes, and classifies suspected microplastic particles into four standard morphological categories: **Fibre**, **Fragment**, **Film**, and **Pellet**.

### Key Capabilities
- **Automated Particle Detection:** Scans optical filter membrane images in milliseconds.
- **Morphometric Characterization:** Automatically extracts major/minor Feret dimensions, area, circularity, and aspect ratio.
- **Dual-Engine Flexibility:** Switch seamlessly between YOLO11 Deep Learning and classical OpenCV morphological algorithms.
- **Scientific Honesty Safeguards:** Enforces strict uncalibrated pixel reporting, suppresses unverified mass/concentration estimations, and flags optical classification uncertainty.
- **Human Biologist Review:** Interactive tools to confirm, reject, or reclassify detected particles before report sign-off.
- **Publication-Ready Export:** Generates standardized CSV inventories and printable HTML audit certificates.

---

## 2. PREREQUISITES & LAUNCH INSTRUCTIONS

### 2.1 System Requirements
- **Operating System:** Windows 10/11, macOS, or Ubuntu Linux 22.04+
- **Python:** Python 3.10 – 3.14 (with `uvicorn`, `fastapi`, `opencv-python`, `torch`, `ultralytics`, `onnxruntime`)
- **Node.js:** Node.js 18+ and npm
- **Web Browser:** Google Chrome, Mozilla Firefox, Microsoft Edge, or Safari (WebGL enabled for 3D graphics)

### 2.2 Launching the Application

Open two terminal windows in the project root directory (`d:\Microcount AI`):

#### Terminal 1: Launch FastAPI Backend Server
```bash
python backend/main.py
```
*Expected Output:*
```
[INIT] Starting MicroCount AI FastAPI server on port 8000...
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
[OK] Genuine YOLO11 PyTorch checkpoint loaded from models/microcount_yolo_trained.pt
[OK] ONNX Runtime session active with: microcount_yolo_trained.onnx
```

#### Terminal 2: Launch Vite Frontend Development Server
```cmd
cmd.exe /c "npm run dev"
```
*Expected Output:*
```
  VITE v5.4.21  ready in 450 ms

  ➜  Local:   http://localhost:3000/
  ➜  Network: use --host to expose
```

Open your browser and navigate to **`http://localhost:3000/`**.

---

## 3. USER INTERFACE WALKTHROUGH

### 3.1 The Editorial Landing Page
The landing page introduces the platform with a dark scientific editorial aesthetic:
- **Branding & Tagline:** `MICROCOUNT AI // SEE THE INVISIBLE. MEASURE THE IMPACT.`
- **Interactive 3D Droplet:** A translucent water droplet rendered in Three.js floating in a starfield particle volume with suspended microplastics. Rotate the droplet with your cursor.
- **Hero Metrics:** Live high-level platform statistics (e.g., detection latency $<20\text{ ms}$, 139 passing regression tests).
- **Navigation Menu:** Access technical specifications, environmental science context, and project documentation via the top navigation bar or hamburger menu.
- **Call to Action:** Click **`START ANALYSIS`** to enter the interactive AI Lab.

---

## 4. STEP-BY-STEP IMAGE ANALYSIS WORKFLOW

```
[Start Analysis] 
       │
       ▼
[Upload Image / Select Benchmark Sample] 
       │
       ▼
[Configure Calibration Scale (µm/px)] 
       │
       ▼
[Set Confidence Threshold & Size Filters] 
       │
       ▼
[Select Inference Engine & Model] 
       │
       ▼
[Run Analysis & Inspect Overlays] 
       │
       ▼
[Perform Biologist Review] 
       │
       ▼
[Export CSV / HTML Report]
```

### Step 1: Access AI Lab Workspace
From the landing page, click the prominent **`START ANALYSIS`** button. The interface transitions smoothly into the dark-themed laboratory workspace.

### Step 2: Upload Microscopy Image or Load Benchmark Sample
You have two options for loading an optical specimen:
1. **Upload Genuine Microscopy Image:** Drag and drop an image file (`.png`, `.jpg`, `.jpeg`, `.bmp`, `.webp`) into the upload dropzone, or click **Browse Files**.
   - *Supported files:* Laboratory filter membrane scans, stereomicroscope captures.
   - *Maximum file size:* 25 MB.
   - *Minimum resolution:* $400 \times 400\text{ px}$.
2. **Select Preloaded Benchmark Sample:** Click one of the three curated benchmark tabs:
   - **Municipal Water Effluent:** Filter substrate with mixed fibres and fragments.
   - **Pelagic Ocean Manta Trawl:** High-salinity surface trawl sample.
   - **Procedural Filter Blank:** Clean negative control membrane for blank certification.

### Step 3: Configure Spatial Calibration Scale
Calibration converts pixel dimensions into physical units ($\mu\text{m}$):
- In the **Viewport Controls** toolbar, locate the **`CALIBRATION`** setting.
- Select your microscope's calibrated scale (e.g., **`1.85 µm/px`** for $40\times$ optical stereo magnification).
- **Uncalibrated Mode:** If the calibration scale is unknown or not calibrated, set the value to `0` or negative. The platform will automatically enter **Uncalibrated Mode**:
  - All particle dimensions will be labeled strictly in pixels (`px`).
  - Mass and volume estimates will be safely marked `N/A`.
  - No physical micrometre claims will be displayed.

### Step 4: Set Detection Confidence & Size Filters
- **Confidence Threshold Slider:** Adjust between $1\%$ and $99\%$. Default is $25\%$ for deep learning, or $5\%$ for high-sensitivity screening.
- **Minimum Length Filter:** Filter out ultra-fine debris below a specific length threshold (e.g., ignore particles $<50\,\mu\text{m}$).

### Step 5: Select Inference Engine & Governance Model
Use the **`ENGINE`** dropdown in the top toolbar to choose your computational pipeline:
- **`YOLO11-Nano (Deep Learning)`:** Neural network detection. When selected, choose from the available models:
  - **Production Baseline (`microcount_yolo_trained`):** Active demonstration model trained on synthetic procedural filters.
  - **Candidate v3 (`microcount_yolo_real_v3_robust`):** Locked Laboratory Reference Standard with lowest counting MAE (29.14) and highest precision.
  - **YOLO11n-P2 GPU (`microcount_yolo11n_p2_gpu_trained`):** 100-epoch RTX 4050 GPU research candidate specializing in small objects (NOT promoted to production due to membrane pore alarms).
  - **Model B (`microcount_yolo_hard_negative`):** Experimental high-recall reference (27.79% recall on test set).
- **`OpenCV (Morphometric Baseline)`:** Classical computer vision using adaptive Gaussian thresholding and connected components. Completely independent of neural network weights.

### Step 6: Execute Detection & Review Pipeline
Click **`RUN ANALYSIS`**. The 7-step pipeline executes in real time:
- Step-by-step progress cards illuminate as each stage completes (Validation $\rightarrow$ Preprocessing $\rightarrow$ Detection $\rightarrow$ Segmentation $\rightarrow$ Classification $\rightarrow$ Measurement $\rightarrow$ Report).
- Total pipeline latency is displayed in milliseconds.

---

## 5. INTERPRETING ANALYSIS RESULTS

### 5.1 Image Quality Assessment Panel
Before evaluating detections, inspect the **Image Quality Assessment** badge:
- **`Good image quality`:** High sharpness ($\sigma^2_L \ge 100$), strong substrate contrast, balanced exposure. Detections have high optical reliability.
- **`Acceptable image quality`:** Moderate contrast or focus. Standard human verification advised.
- **`Review required: Marginal focus`:** Optical blur detected ($\sigma^2_L < 80$). Fine particle boundaries may be imprecise.
- **`Review required: Low contrast`:** Filter background exhibits minimal contrast against particles.
- **`Review required: Dense field`:** Particle crowding detected ($>25\%$ edge density); check for overlapping particles.
- **`REJECTED`:** Critical blur, underexposure, or non-microscopy image. Analysis is halted to maintain scientific integrity.

### 5.2 Morphology Summary & Distribution
Review the breakdown across the four optical classes:
- **Fibre:** Blue/Lime markers with high aspect ratios.
- **Fragment:** Irregular angular shards.
- **Film:** Planar, translucent flakes.
- **Pellet:** Spheroidal nurdles/beads.

### 5.3 Interactive Canvas Inspection
- **Pan & Zoom:** Use the mouse wheel or slider to zoom up to $400\%$. Drag to pan across large filter membranes.
- **Scale Bar:** A dynamic scale bar in the bottom corner automatically updates based on zoom level and calibration scale.
- **Overlay Toggles:** Check or uncheck **Boxes**, **Centroids**, **Labels**, or **Segmentation Contours** to customize the visualization.
- **Particle Selection:** Click any bounding box on the canvas or click a row in the particle table to highlight the particle and inspect its granular parameters (Feret length, width, area, circularity, uncertainty tier).

---

## 6. HUMAN BIOLOGIST REVIEW & FEEDBACK WORKFLOW

MICROCOUNT AI embraces the principle that AI assists, but human scientists verify:

```
[Select Particle] ──▶ [Inspect Contour & Metrics] ──▶ [Choose Action]
                                                             │
                    ┌─────────────────┬──────────────────────┴───────────────────┐
                    ▼                 ▼                                          ▼
             [Confirm Particle]  [Reclassify Morphology]                  [Reject False Positive]
             (Valid MP verified) (e.g., Fragment -> Fibre)                (e.g., Bubble, Salt Crystal)
```

1. **Select Candidate:** Click a particle in the viewport or table.
2. **Review Uncertainty Tier:** Check the particle's uncertainty status:
   - `HIGHER_CONFIDENCE_CANDIDATE`: Clear morphology and contrast.
   - `UNCERTAIN_CANDIDATE`: Ambiguous boundary; inspect closely.
   - `LOW_CONTRAST_REQUIRING_REVIEW`: Low contrast against substrate.
   - `POSSIBLE_OPTICAL_ARTIFACT`: Check whether this is an open filter membrane pore.
3. **Take Action:**
   - **Confirm:** Marks particle as human-verified.
   - **Reclassify:** Change class (e.g., if a curved fiber was misclassified as a fragment).
   - **Reject:** Exclude the candidate from the final count (e.g., optical glare, salt crystal, lint artifact).
4. **Log Ground Truth:** Enter laboratory notes (e.g., *"Confirmed PE shard under 40x polarised light"*) and submit. Feedback is permanently stored in `data/feedback_queue/` for future model retraining audits.

---

## 7. GENERATING & EXPORTING LABORATORY REPORTS

Click **`EXPORT REPORT`** at the top right of the AI Lab:

### Option A: Download CSV Inventory (`.csv`)
Exports a complete comma-separated data table for spreadsheet analysis:
- Includes: `Particle_ID`, `Morphology`, `Confidence`, `Length`, `Width`, `Area`, `Aspect_Ratio`, `Circularity`, `Size_Bracket`, `Estimated_Mass`, `Uncertainty_Tier`, and `Chemical_Verification_Status`.
- If uncalibrated, dimension columns automatically switch to pixel headers (`Length_px`, `Width_px`, `Area_px`) and mass is set to `N/A`.

### Option B: Generate Printable HTML Audit Certificate (`.html`)
Opens a publication-ready, formal environmental laboratory certificate in a new browser tab:
- **Header:** MICROCOUNT AI official branding, Sample ID, timestamp, original filename, and image resolution.
- **Model Governance:** Explicitly identifies the exact model used, version, and governance role (e.g., *"Locked Laboratory Reference Standard"* vs *"Production Demonstration Baseline"*).
- **Measurement Safeguards:** Clearly denotes calibration status and states that particles/litre is suppressed due to unrecorded filtration volume.
- **Particle Inventory Table:** Complete inventory of all confirmed particles with units matching calibration status.
- **FTIR/Raman Disclaimer:** Prominently displays the mandatory scientific disclosure that optical morphology is screening only and spectroscopic confirmation is required.
- **Print / Save as PDF:** Use your browser's Print dialog (`Ctrl+P` / `Cmd+P`) and choose **Save as PDF** to generate an archival PDF report.

---

## 8. TROUBLESHOOTING & COMMON QUESTIONS

### Q1: Why are my measurements in pixels (`px`) instead of micrometres ($\mu\text{m}$)?
**Answer:** The calibration setting is set to `0` or uncalibrated. Enter your microscope's physical calibration scale (e.g., `1.85 µm/px`) in the **Calibration** toolbar to enable physical units and mass estimation.

### Q2: Why does the report say "N/A" for particles per litre?
**Answer:** In accordance with NOAA microplastic guidelines, calculating volumetric concentration requires knowing the exact volume of water filtered (e.g., 5.0 Litres) and the active filtration area of the membrane disk. Because optical images do not encode filtration volume, MICROCOUNT AI refuses to fabricate concentration estimates.

### Q3: Why does Candidate v3 detect fewer particles than YOLO11n-P2?
**Answer:** Candidate v3 is regularized against filter membrane pores and achieves high precision (38.2% to 57.9%) with very few false positives (170 FP across 14 images). YOLO11n-P2 has higher sensitivity for tiny specks but triggers false alarms on membrane pores (1,065 FP). For reliable particle counting, Candidate v3 is the laboratory reference standard.

### Q4: Can I use MICROCOUNT AI to prove that a particle is Polyethylene?
**Answer:** No. Optical microscopy reveals only morphology (color, shape, dimensions). Vibrational spectroscopy ($\mu$-FTIR or Raman) is legally and scientifically required to prove polymer chemical composition. MICROCOUNT AI provides pre-screening to locate candidates for spectroscopic targeting.
