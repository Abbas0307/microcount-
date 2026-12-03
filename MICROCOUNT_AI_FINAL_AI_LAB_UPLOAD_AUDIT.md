# MICROCOUNT AI — FINAL END-TO-END AI LAB AUDIT & REAL IMAGE UPLOAD TESTING REPORT

**Course / Program:** Biology for Engineers  
**System Under Test:** MICROCOUNT AI (v2.0.1)  
**Audit Date:** November 8, 2026  
**Auditor Roles:** Senior QA Automation Engineer, Computer Vision Engineer, Full-Stack Developer, Scientific Software Auditor, and Product Reviewer  
**Audit Scope:** End-to-end real image upload, real inference execution, UI results presentation, overlay interactions, and scientific integrity  

---

## 1. Executive Summary

This independent end-to-end audit evaluated the central operational question:
> **When a user independently uploads a microscopy image into AI Lab, does the application actually analyse it and produce a complete, understandable, scientifically responsible final result?**

### Audit Findings Summary:
1. **Critical Defect Discovered and Repaired:**
   Prior to this audit, when a real user clicked "UPLOAD SPECIMEN" and selected an image via the system file dialog, `<input type="file" onChange={handleFileUpload} />` passed the synthetic React ChangeEvent `e` directly as the `file` argument. Because `e.type === 'change'`, the condition `if (!file || !file.type.startsWith('image/'))` failed silently. **Real independent uploads through the file dialog did not execute.**
   - **Correction Applied:** `handleFileUpload` was upgraded to resolve `file` from either direct File objects or ChangeEvents (`e.target.files[0]`), validate image formats, reset the input value (enabling duplicate uploads), clear stale previous results immediately, and support drag-and-drop onto the microscopy viewport.
2. **Real Inference Pipeline Verified:**
   With the upload defect resolved, real images (PNG, JPG) uploaded by the user are actively decoded, validated by the optical quality gate, and analyzed by the frozen production model (`microcount_yolo_real_v3_robust.pt` at $\text{conf} \ge 0.05$).
3. **Full Analysis Presentation:**
   The AI Lab workstation computes and renders:
   - Total detected particles.
   - Individual class counts for **Fibre**, **Fragment**, **Film**, and **Pellet** with $100\%$ mathematical reconciliation ($\text{Total} \equiv \text{Fibre} + \text{Fragment} + \text{Film} + \text{Pellet}$).
   - Particle measurements in physical units ($\mu\text{m}$, $\mu\text{m}^2$) when calibrated, or strictly in pixel dimensions ($\text{px}$, $\text{px}^2$) when uncalibrated.
   - Bounding box overlays, category pills, Feret diameters, and human biologist review actions (Confirm / Reclassify / Reject).
4. **Automated Optical Safeguards Enforced:**
   - **Optical Blur / Focus Disqualification:** An out-of-focus nylon specimen (`Nylon (11).jpg`, focus score 17.3 < 50.0) was rejected by the quality gate (`Status: REJECTED`), preventing corrupted analysis.
   - **Composite Image Safeguard:** A stitched multi-panel collage (`composite_field_2172x724.png`) triggered the FOV selection safeguard (`Status: REQUIRES_FIELD_SELECTION`) and withheld report generation.
   - **Negative Procedural Blank:** Clean polycarbonate filter (`SMP_0001.png`) yielded exactly 0 detections ($N = 0$), verifying clean filter certification without pore false alarms.
5. **Regression & Build Status:**
   - Pytest regression suite: **228 of 228 tests passed (100% pass rate)**.
   - Vite production build: `npm run build` compiled 2,077 modules with 0 errors.

---

## 2. Test Environment & Application Architecture

- **Backend:** FastAPI (Python 3.14.5) on `http://127.0.0.1:8000` (Uptime: Healthy)
- **Frontend:** React 18, Vite 5, Tailwind CSS on `http://127.0.0.1:5173`
- **Active Production Model:** `models/microcount_yolo_real_v3_robust.pt`
  - **SHA-256:** `099083f38e9e7b59e0b7bfd59037082856d07aae85aa4167c743d744e5c376d3` (Verified unchanged)
- **Alternative Models:**
  - Candidate P2: `models/microcount_yolo11n_p2_gpu_trained.pt` (SHA-256: `4efd5cbcd269...`)
  - Model B: `models/microcount_yolo_hard_negative.pt` (SHA-256: `9fb1b3d93ac6...`)
  - Synthetic Baseline v1: `models/microcount_yolo_trained.pt` (SHA-256: `b12d88020b81...`)
- **Automated CDP Testing Harness:** Chrome Headless v142 via Chrome DevTools Protocol (CDP)

---

## 3. Real Independent Image Upload Audit Results

Each test image was uploaded independently through the browser UI and evaluated against the backend API endpoint (`POST /api/analyze`).

| Test # | Specimen Description | Filename | Format & Dimensions | Model Engine | Conf Thr | Backend Status | Fibre | Frag | Film | Pellet | Total | Reconciled? | Key Safeguard / Outcome | Screenshot Evidence |
| :---: | :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| **1** | Real PE Fragments | `REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_10.png` | PNG, 400×400 | Candidate v3 | 0.05 | `SUCCESS` | 0 | 2 | 2 | 0 | 4 | **YES** | Calibrated metrology, precise fragment & film boxes | `FINAL_AUDIT_02_REAL_UPLOAD_FRAGMENTS.png` |
| **2** | Real Multiclass Field | `REAL_PS_SDS_0.01mM_PS_3.1_10_7_21.png` | PNG, 400×400 | Candidate v3 | 0.05 | `SUCCESS` | 0 | 20 | 4 | 0 | 24 | **YES** | Dense multi-particle field; 24 particles categorized | `FINAL_AUDIT_03_REAL_UPLOAD_FIBRES_MULTICLASS.png` |
| **3** | Real Multiclass Field 2 | `REAL_PS_SDS_0.025_mM_25_PS_3.1_10_7_10.png` | PNG, 400×400 | Candidate v3 | 0.05 | `SUCCESS` | 0 | 38 | 0 | 0 | 38 | **YES** | 38 fragments localized with high confidence | Verified via API & UI |
| **4** | Clean Filter Blank | `SMP_0001.png` | PNG, 1024×1024 | Candidate v3 | 0.05 | `SUCCESS` | 0 | 0 | 0 | 0 | 0 | **YES** | Zero false positives on membrane pores; clean certified | `FINAL_AUDIT_04_BLANK_NEGATIVE_CONTROL.png` |
| **5** | Two-Panel Composite | `composite_field_2172x724.png` | PNG, 2172×724 | Candidate v3 | 0.05 | `REQUIRES_FIELD_SELECTION` | 0 | 0 | 0 | 0 | 0 | **YES** | Quality gate flagged collage; prompted FOV crop | `FINAL_AUDIT_05_COMPOSITE_SAFEGUARD.png` |
| **6** | Out-of-Focus Nylon | `Nylon (11).jpg` | JPEG, 1280×960 | Candidate v3 | 0.05 | `REJECTED` | 0 | 0 | 0 | 0 | 0 | **YES** | Focus score 17.3 < 50.0; analysis blocked with warning | `FINAL_AUDIT_06_OPTICAL_BLUR_REJECTION.png` |
| **7** | Procedural Benchmark 1 | `SMP_0006.png` | PNG, 1024×1024 | OpenCV Morph | 0.05 | `SUCCESS` | 4 | 1 | 1 | 35 | 41 | **YES** | All 4 morphology classes present and classified | Verified via API & UI |
| **8** | Procedural Benchmark 2 | `SMP_0016.png` | PNG, 1024×1024 | OpenCV Morph | 0.05 | `SUCCESS` | 2 | 1 | 0 | 26 | 29 | **YES** | Elongated fibres and spherical pellets detected | Verified via API & UI |
| **9** | Unsupported File Type | `package.json` | Text / JSON | Candidate v3 | 0.05 | `ABORTED_CLIENT` | 0 | 0 | 0 | 0 | 0 | **YES** | Toast alert: Disqualified non-image format | Verified via UI |
| **10** | Duplicate Re-upload | `REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_10.png` | PNG, 400×400 | Candidate v3 | 0.05 | `SUCCESS` | 0 | 2 | 2 | 0 | 4 | **YES** | Value reset enables immediate re-analysis | Verified via UI |

---

## 4. Key Verification Questions Answered

### Q1: Is the image not silently replaced with a demo image?
**VERIFIED.** When the user uploads an image, `setUserUploadedSrc(src)` and `userFileName` are set. The canvas renders the uploaded micrograph, and `Active Specimen: Uploaded: <filename>` appears in the status bar. Preloaded demo specimens are not substituted.

### Q2: Does the backend call the actual production checkpoint?
**VERIFIED.** Network logs confirm `POST /api/analyze` passes `model_id=microcount_yolo_real_v3_robust`. The backend loads the frozen checkpoint `models/microcount_yolo_real_v3_robust.pt` (SHA-256: `099083f38e9e...`).

### Q3: Are stale results cleared between uploads?
**VERIFIED.** At the start of a new upload, `setAnalysisResult(null)` and `setSelectedParticleId(null)` wipe the previous bounding boxes and counts immediately. Stale particles from image $N-1$ never persist onto image $N$.

### Q4: Are particle measurements scientifically valid?
**VERIFIED.**
- For uncalibrated images, dimensions are strictly reported in `px` (Feret length in pixels, bounding box area in $\text{px}^2$).
- For calibrated images ($1.85\,\mu\text{m/px}$), length in $\mu\text{m} = \text{feret\_px} \times 1.85$ and area in $\mu\text{m}^2 = \text{area\_px} \times 1.85^2$.
- Mass estimation is explicitly marked as "Approximate Hydrodynamic Volume Estimate ($\mu\text{g}$)".
- Concentration per liter is withheld with: *"Unavailable: Requires filtration volume (L) and filter area"*.
