# MICROCOUNT AI — ACADEMIC DEMONSTRATION GUIDE
## 11-Step Academic Presentation Script & Live Defense Guide
**Course:** Biology for Engineers  
**Target Audience:** Evaluation Panel, Course Instructors & Academic Reviewers  
**Demonstration Duration:** 10 – 15 Minutes  
**Software Version:** 1.1.0  
**Status:** Approved Official Demonstration Script  

---

## 1. PRE-DEMONSTRATION SETUP CHECKLIST

Before beginning the evaluation presentation, ensure both local server daemons are running and ready:

### Terminal 1: Launch FastAPI Backend Server
```bash
python backend/main.py
```
- Verify: Port `8000` is active. Health check returns 200 at `http://127.0.0.1:8000/health`.

### Terminal 2: Launch Vite Frontend Server
```cmd
cmd.exe /c "npm run dev"
```
- Verify: Port `3000` is active. Open Google Chrome or Firefox to `http://localhost:3000/`.

### Verified Demonstration Image Assets on Disk
Keep the following genuine microscopy image paths accessible for drag-and-drop demonstration:
1. **Real Polyethylene Particles:** `data/real/split/train/images/REAL_PE_SDS_0.01mM_10_PE_3.1_10_7_13.png`
2. **Real Polystyrene Particles:** `data/real/split/train/images/REAL_PS_SDS_0.01mM_PS_3.1_10_7_11.png`
3. **Procedural Membrane Blank (Negative Control):** `data/background/SMP_0001.png`

---

## 2. THE 11-STEP DEMONSTRATION SCRIPT

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ MICROCOUNT AI — 11-STEP DEMONSTRATION WORKFLOW                             │
├───────┬─────────────────────────────────────────────────────────────────────┤
│ Step 1│ Introduction & Environmental Engineering Motivation                 │
│ Step 2│ Environmental Water Sample Preparation & Filtration Workflow        │
│ Step 3│ Editorial Landing Page & Interactive 3D Droplet Visualization       │
│ Step 4│ Entering AI Lab & Loading Specimen Image                            │
│ Step 5│ Scientific Image Quality Assessment & Review Flags                  │
│ Step 6│ Dual-Engine Inference: Deep Learning vs OpenCV Baseline             │
│ Step 7│ Visualizing Overlays & 4-Tier Uncertainty Categories               │
│ Step 8│ Morphology Classification & ISO/NOAA Size Fraction Distribution     │
│ Step 9│ Scientific Measurement Integrity (Calibrated µm vs Uncalibrated px)│
│ Step10│ Human Biologist Review & Feedback Loop Demonstration                │
│ Step11│ Exporting Official CSV Data Inventory & HTML Audit Certificate      │
└───────┴─────────────────────────────────────────────────────────────────────┘
```

---

### Step 1: Project Introduction & Motivation (1 Minute)
- **Action:** Open `http://localhost:3000/`. Stand at the landing page.
- **Presenter Talking Points:**
  > *"Good morning, professors and evaluators. Today we present MICROCOUNT AI, an AI-assisted optical microscopy analysis platform developed for Biology for Engineers.*
  > *Microplastic pollution in drinking water and aquatic ecosystems is an urgent global challenge. However, environmental monitoring is constrained by a major laboratory bottleneck: manual stereomicroscopy. A single 47 mm water-filter membrane can take an experienced biologist 2 to 6 hours to count manually, with error rates often exceeding 50% due to visual fatigue and inorganic debris.*
  > *MICROCOUNT AI solves this by automating the 7-step analysis pipeline—from image validation and preprocessing to detection, segmentation, sizing, and publication-ready reporting—while enforcing strict scientific honesty."*

---

### Step 2: Environmental Water Sample Preparation Workflow (1 Minute)
- **Action:** Point to the system architecture diagram or explain the wet-lab workflow.
- **Presenter Talking Points:**
  > *"Our software does not operate in a vacuum—it is designed to integrate directly into standard environmental laboratory protocols like the NOAA Marine Debris Program and ISO 21960:*
  > *First, an environmental water sample (e.g., 5 litres of wastewater effluent or river water) is collected.*
  > *Second, organic matter is chemically digested using 30% hydrogen peroxide or Fenton's reagent at 60°C for 24 hours to eliminate natural algae and cellular matter.*
  > *Third, the digested fluid is vacuum-filtered onto a 0.45 µm nitrocellulose membrane filter.*
  > *Fourth, the filter membrane is dried, stabilized in a desiccator, and photographed under a stereomicroscope at 10x to 40x optical magnification.*
  > *MICROCOUNT AI then analyzes these optical frames directly."*

---

### Step 3: Explore the Editorial Landing Page & 3D Droplet Scene (1.5 Minutes)
- **Action:** Move your cursor across the landing page. Rotate the translucent 3D water droplet. Point out the floating microplastic particles.
- **Presenter Talking Points:**
  > *"Notice the editorial design language of our platform. We avoided generic dashboard templates in favor of a bespoke scientific editorial design: Midnight Black (`#080B0C`), Acidic Lime (`#B7F000`), and Cobalt Blue (`#2457E6`), with typography set in Sora, Manrope, and technical labels in IBM Plex Mono.*
  > *Here in the center, rendered via Three.js and React Three Fiber, is an interactive 3D water droplet containing suspended microplastic particles—blue fragmented shards and green fibers. As we rotate the droplet, the realistic refraction, Fresnel lighting, and starfield particle volume reflect our core mission: 'SEE THE INVISIBLE. MEASURE THE IMPACT.'*
  > *Now let us enter the laboratory by clicking 'START ANALYSIS'."*

---

### Step 4: Initiate Analysis & Load Microscopy Specimen (1.5 Minutes)
- **Action:** Click **`START ANALYSIS`**. In the AI Lab workspace, either select the preloaded benchmark tab **`Municipal Water Effluent`** or drag and drop `data/real/split/train/images/REAL_PE_SDS_0.01mM_10_PE_3.1_10_7_13.png`.
- **Presenter Talking Points:**
  > *"We are now inside the AI Lab. The interface provides two modes for loading specimens:*
  > *First, we have curated benchmark datasets—such as municipal wastewater effluent and procedural filter blanks.*
  > *Second, we can drag and drop genuine microscopy images directly into the dropzone. Here we upload a genuine optical microscopy frame from the Cornell University PEESE microplastics benchmark, showing authentic polyethylene particles captured on a filter substrate."*

---

### Step 5: Demonstrate Scientific Image Quality Assessment (1 Minute)
- **Action:** Point to the **Image Quality Assessment** panel in the metadata sidebar.
- **Presenter Talking Points:**
  > *"Before any AI model touches the image, MICROCOUNT AI executes Step 1 of our pipeline: Image Quality Validation.*
  > *The engine evaluates the physical properties of the optical frame:*
  > *1. Focus Score: It calculates the Laplacian variance. Scores above 100 indicate crisp particle edges; scores below 50 trigger automatic rejection.*
  > *2. Substrate Contrast: It measures luminance standard deviation across the filter.*
  > *3. Crowding Density: It evaluates edge density to check for overlapping particles.*
  > *Here, the sample passes with 'Good image quality'—sharpness 1420.5, mean luminance 148.2, confirming reliable boundary delineation."*

---

### Step 6: Execute Dual-Engine Detection (2 Minutes)
- **Action:** Click **`RUN ANALYSIS`** with `YOLO11-Nano (Deep Learning)`. Observe the step cards lighting up. Then switch the `ENGINE` dropdown to `OpenCV (Morphometric Baseline)` and re-run.
- **Presenter Talking Points:**
  > *"Notice our dual-engine architecture:*
  > *Engine A is YOLO11 Deep Learning, operating on 416x416 tensors in just 18 milliseconds.*
  > *Engine B is our classical OpenCV Morphometric Baseline, using adaptive Gaussian thresholding, elliptical morphological opening, and connected-component contour fitting.*
  > *This dual-engine approach gives environmental auditors complete independence from black-box neural networks. If an auditor wishes to verify counts without learned weights, the deterministic OpenCV baseline executes the exact same 7-step pipeline."*

---

### Step 7: Inspect Overlays & 4-Tier Uncertainty Categories (1.5 Minutes)
- **Action:** Toggle on the canvas overlays (**Boxes**, **Centroids**, **Labels**, **Contours**). Zoom in to 200%. Click on an individual particle.
- **Presenter Talking Points:**
  > *"Examining the viewport, each detected particle is bounded by a sub-pixel contour and color-coded bounding box.*
  > *Crucially, we do not treat all detections equally. MICROCOUNT AI implements an empirical 4-Tier Uncertainty Engine:*
  > *1. Higher Confidence Candidates: High logit score and strong Michelson contrast against the background.*
  > *2. Uncertain Candidates: Moderate confidence requiring standard biologist confirmation.*
  > *3. Low Contrast Requiring Review: Particles whose luminance is close to the substrate.*
  > *4. Possible Optical Artifacts: Tiny features scrutinized to prevent false alarms on filter membrane pores.*
  > *This level of transparency is essential for scientific integrity."*

---

### Step 8: Morphology Classification & ISO/NOAA Size Fractions (1.5 Minutes)
- **Action:** Point to the **Morphology Breakdown** and the **Size Fraction Histogram** in the sidebar.
- **Presenter Talking Points:**
  > *"In Steps 5 and 6, the system classifies each candidate into one of four standard optical morphology categories:*
  > *Fibre: Elongated particles with an aspect ratio greater than 3.0.*
  > *Fragment: Rigid, angular shards with irregular fracture margins.*
  > *Film: Transparent, planar polygonal flakes.*
  > *Pellet: Spherical microbeads and nurdles.*
  > *Furthermore, all particles are automatically sorted into standard ISO/NOAA size brackets: 1 to 100 µm, 100 to 300 µm, 300 to 1000 µm, and coarse microplastics up to 5000 µm."*

---

### Step 9: Demonstrate Scientific Measurement Integrity (2 Minutes)
- **Action:** 
  1. Show the measurements with **`Calibration: 1.85 µm/px`** active: point to physical length ($\mu\text{m}$), area ($\mu\text{m}^2$), and estimated mass ($\mu\text{g}$).
  2. Switch the calibration setting to `0` or uncalibrated. Show that dimensions immediately switch to **`px`**, mass becomes **`N/A`**, and micrometres disappear.
  3. Point out that **`Particles per Litre`** is explicitly marked `Unavailable`.
- **Presenter Talking Points:**
  > *"This brings us to the core scientific safeguard of MICROCOUNT AI: Measurement Integrity.*
  > *When a microscope calibration scale is provided—such as 1.85 µm/px for 40x magnification—the platform computes physical dimensions, equivalent spherical diameters, and prolate ellipsoid mass estimations.*
  > *Watch what happens when calibration is unavailable:*
  > *The software immediately transitions into Uncalibrated Mode. All dimensions are reported strictly in pixels (`px`). Mass calculation is blocked and marked N/A. We never fabricate physical micrometres.*
  > *Furthermore, notice that 'Particles per Litre' is suppressed across all reports. Why? Because calculating volumetric concentration requires recorded filtration volume and membrane surface area. Standard microscopy images do not encode water volume, and calculating it without verified filtration records is scientifically fraudulent."*

---

### Step 10: Demonstrate Human Biologist Review & Feedback Loop (1.5 Minutes)
- **Action:** Select a particle on canvas. Click **`RECLASSIFY`** (e.g., change Fragment to Fibre) or click **`CONFIRM`**. Add a short note (*"Confirmed under polarized light"*). Click **Submit Feedback**.
- **Presenter Talking Points:**
  > *"MICROCOUNT AI adheres to the philosophy of Human-in-the-Loop engineering. The AI assists, but the human biologist signs off.*
  > *A laboratory technician can click any particle, inspect its sub-pixel contour, and verify or adjust the classification.*
  > *When feedback is submitted, the record is immediately committed to our JSONL audit queue at `data/feedback_queue/reviews.jsonl`. This preserves an auditable ground-truth record for laboratory compliance and future model retraining."*

---

### Step 11: Export Official Reports & Conclude (1.5 Minutes)
- **Action:** Click **`EXPORT REPORT`**. Download the **CSV** file, and then click **HTML Audit Certificate** to open the certificate in a new browser tab.
- **Presenter Talking Points:**
  > *"Finally, we generate our publication-ready reports:*
  > *1. The CSV export outputs a complete particle inventory with exact bounding coordinates, Feret dimensions, circularity, aspect ratio, uncertainty tier, and calibration status.*
  > *2. The HTML Environmental Audit Report provides a formal laboratory certificate complete with sample ID, timestamp, model identity, governance role, aggregate statistics, and annotated visual overlay.*
  > *Most importantly, notice the prominent scientific disclosure at the bottom of the certificate: It states that optical stereomicroscopy provides morphological screening only, and chemical verification via FTIR or Raman spectroscopy is mandatory for polymer confirmation.*
  > *In conclusion, MICROCOUNT AI demonstrates 139 passing regression tests, strict model governance, and complete scientific honesty. We are now ready for your questions."*

---

## 3. ANTICIPATED PROFESSOR QUESTIONS & DEFENSIBLE SCIENTIFIC ANSWERS

### Q1: Why did you reject promoting your 100-epoch YOLO11n-P2 GPU model to production?
**Answer:**
> *"That was one of our most important scientific decisions. In Phase 20, we trained YOLO11n-P2 on our RTX 4050 GPU, and it achieved our highest test mAP@50 (5.12%) and highest True Positives (157). However, when we evaluated it on our locked test set, its high-resolution stride-4 head triggered 1,065 false alarms on nitrocellulose filter membrane pores, dropping precision to 12.85%. In environmental monitoring, a high false-alarm rate is unacceptable. Therefore, Candidate v3 (`microcount_yolo_real_v3_robust.pt`), which incorporates membrane negative mining and achieves 38.2% to 57.9% precision with only 170 false alarms, remains our locked laboratory reference standard. P2 is preserved strictly as a research candidate."*

### Q2: Why did all three models achieve 0% recall on the Pellet class in the locked test set?
**Answer:**
> *"That finding highlights the critical issue of optical domain shift. The 310 test pellets in the Cornell PEESE dataset were photographed as spherical beads resting on dark-field glass slides. Our training data, however, consisted of environmental plastics on white reflective filter membranes. On dark glass, particles appear as specular highlights with inverted contrast. Because our models were regularized to ignore background glare, they misclassified all visible pellets as Fragments. This taught us that microscopy AI models cannot be transferred between membrane filtration and dark-field glass substrates without explicit substrate domain adaptation."*

### Q3: How do you justify estimating particle mass from a 2D optical image?
**Answer:**
> *"We model particles as prolate ellipsoids rotating around their major Feret axis ($V = \frac{4}{3}\pi \frac{L}{2} (\frac{W}{2})^2$) with an assumed mean polymer density of $1.05\text{ g/cm}^3$. In our scientific limitations document (`MICROCOUNT_AI_SCIENTIFIC_LIMITATIONS.md`), we explicitly document that this is an approximation: 2D images cannot measure $Z$-axis thickness, and planar films can have their mass overestimated by $3\times$ to $10\times$. For this reason, mass is presented as an indicative screening metric, and it is completely suppressed if the image lacks spatial calibration."*

### Q4: Can this software replace FTIR or Raman spectroscopy?
**Answer:**
> *"No, and we explicitly mandate that it cannot. Optical stereomicroscopy captures only morphology. Dyed cotton fibers look identical to polyester fibers under visible light. Per NOAA and ISO 24187 criteria, vibrational spectroscopy (FTIR/Raman) is mandatory to confirm polymer chemical identity. MICROCOUNT AI serves as a high-throughput pre-screening tool to locate and size particles, allowing laboratories to target their expensive, slow FTIR lasers directly to verified candidate coordinates."*

---

## 4. DEMONSTRATION FALLBACK & OFFLINE PROCEDURES

- **If the Vite frontend development server stops:** Restart it with `cmd.exe /c "npm run dev"`.
- **If the FastAPI backend is interrupted:** Restart with `python backend/main.py`.
- **If network is unavailable:** The entire system runs 100% locally on `127.0.0.1:8000` and `localhost:3000` without requiring internet access or cloud APIs.
- **Preloaded Benchmark Samples:** If user image upload is skipped, click **`sample-water`** in the AI Lab to run the complete demonstration using preloaded, verified laboratory metrics.
