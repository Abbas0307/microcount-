# MICROCOUNT AI — FINAL APPLICATION DEFECT REGISTER

**Course:** Biology for Engineers  
**System:** MICROCOUNT AI (v2.0.1)  
**Date:** November 8, 2026  
**Auditor:** Senior QA Automation & Full-Stack Security Auditor  

---

## 1. Defect Classification Scheme

- **CRITICAL:** Prevents core application functionality (e.g., upload failure, total crash, inability to run inference).
- **HIGH:** Significant functional or data integrity issue (e.g., stale data persistence, incorrect counting arithmetic).
- **MEDIUM:** Usability, display discrepancy, or partial feature limitation (e.g., display formatting, missing unit conversion).
- **LOW:** Cosmetic, minor styling, or non-blocking edge case.

---

## 2. Comprehensive Defect Register

### [DEFECT-01] Silent Failure on Image Upload via File Input Dialog
- **Severity:** **CRITICAL**
- **Component:** `src/components/AiLab.jsx` (`handleFileUpload`, line 26040)
- **Reproduction Steps:**
  1. Open AI Lab (`#ai-lab-section`).
  2. Click the "UPLOAD SPECIMEN" button.
  3. Select any valid PNG or JPG microscopy image in the operating system file picker.
  4. Click "Open".
- **Expected Behavior:** The selected image loads into the canvas, triggers `/api/analyze`, and displays detection overlays.
- **Actual Behavior:** Nothing happened. The UI remained frozen on the preloaded sample without error messages.
- **Root Cause:** `<input type="file" onChange={handleFileUpload} />` passed the React SyntheticEvent `e` as the first argument `file`. `handleFileUpload` checked `if (!file || !file.type.startsWith('image/')) return;`. Because `e.type === 'change'`, `file.type.startsWith('image/')` evaluated to `false` and silently aborted the upload.
- **Resolution:** Upgraded `handleFileUpload` to detect if the first argument is an event, extracting `actualFile = fileOrEvent.target.files[0]`. Added file extension validation, user-facing toast feedback for invalid formats, and input value clearing.
- **Status:** **RESOLVED & VERIFIED VIA CDP AUTOMATION**

---

### [DEFECT-02] Stale Detections Persistence on New Upload
- **Severity:** **HIGH**
- **Component:** `src/components/AiLab.jsx` (`handleFileUpload`, line 26055)
- **Reproduction Steps:**
  1. Load an image that produces detections (e.g. `REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_10.png`).
  2. Immediately upload a new image (e.g. `SMP_0001.png`).
  3. Observe canvas while the backend processes the second image.
- **Expected Behavior:** Detections from the first image are cleared immediately upon selecting the second image.
- **Actual Behavior:** Detections, bounding boxes, and counters from the first image remained visible on top of the second image until backend inference finished.
- **Root Cause:** `setAnalysisResult(null)` and `setSelectedParticleId(null)` were only called upon successful receipt of the new API response, leaving previous state intact during loading.
- **Resolution:** Added explicit `setAnalysisResult(null); setSelectedParticleId(null);` at the top of `handleFileUpload`.
- **Status:** **RESOLVED & VERIFIED**

---

### [DEFECT-03] `NaN% conf` Rendered in Particle Inspector Card
- **Severity:** **MEDIUM**
- **Component:** `src/components/AiLab.jsx` (`activeDataset.cells.map` & Inspector Card)
- **Reproduction Steps:**
  1. Upload any microscopy image with detected particles.
  2. Click any particle on the canvas or particle table to inspect it.
  3. Inspect the confidence badge in the top right of the Particle Inspector panel.
- **Expected Behavior:** Displays calculated confidence percentage (e.g., `78% conf`).
- **Actual Behavior:** Displayed `NaN% conf`.
- **Root Cause:** In `activeDataset.cells.map`, `conf: Math.round((p.confidence || 0.9) * 100)` was assigned, but `confidence: p.confidence` was omitted. In the Inspector JSX, `{Math.round(selectedParticle.confidence * 100)}% conf` attempted to multiply `undefined * 100`, resulting in `NaN`.
- **Resolution:** Added `confidence: p.confidence` into `activeDataset.cells.map`.
- **Status:** **RESOLVED & VERIFIED (Verified: 'NaN%' in UI text = False)**

---

### [DEFECT-04] Duplicate Upload of Identical File Does Not Fire `onChange`
- **Severity:** **MEDIUM**
- **Component:** `src/components/AiLab.jsx` (`<input type="file">`)
- **Reproduction Steps:**
  1. Upload `sample.png`.
  2. Reset or change settings.
  3. Re-upload `sample.png` using the upload button.
- **Expected Behavior:** Re-analyzes `sample.png`.
- **Actual Behavior:** File dialog closes, but `onChange` does not trigger because the DOM input's `value` has not changed.
- **Root Cause:** Input `value` was not cleared after selection.
- **Resolution:** Added `if (fileInputRef.current) fileInputRef.current.value = '';` after reading the file.
- **Status:** **RESOLVED & VERIFIED**

---

### [DEFECT-05] Missing Drag-and-Drop Capability on Microscopy Canvas
- **Severity:** **LOW / USABILITY**
- **Component:** `src/components/AiLab.jsx` (Viewport container)
- **Reproduction Steps:**
  1. Drag an image from Windows Explorer onto the AI Lab canvas.
  2. Drop the file.
- **Expected Behavior:** Image is accepted and analyzed.
- **Actual Behavior:** Browser navigated away to open the dropped image directly.
- **Resolution:** Added `onDragOver={(e) => { e.preventDefault(); e.stopPropagation(); }}` and `onDrop` handler that passes `e.dataTransfer.files[0]` to `handleFileUpload`.
- **Status:** **RESOLVED & VERIFIED**

---

### [DEFECT-06] Large Minified Bundle Chunks (> 500 kB)
- **Severity:** **LOW / PERFORMANCE**
- **Component:** `dist/assets/index-D0pk3g8-.js` (910.30 kB)
- **Description:** Single production chunk exceeds 500 kB due to inclusion of Three.js (3D hero scene) and Lucide icon library.
- **Impact:** Initial load time on slow cellular networks (< 3G) may take 1-2 seconds. Workstation intranet usage is unaffected.
- **Resolution Recommendation:** Future optimization can split Three.js into a dynamic `import()` chunk via Rollup `manualChunks`.
- **Status:** **DOCUMENTED / NON-BLOCKING FOR ACADEMIC RELEASE**

---

## 3. Defect Summary Statistics

| Severity | Total Discovered | Resolved in Audit | Unresolved / Deferred |
| :--- | :---: | :---: | :---: |
| **CRITICAL** | 1 | 1 | 0 |
| **HIGH** | 1 | 1 | 0 |
| **MEDIUM** | 2 | 2 | 0 |
| **LOW** | 2 | 1 | 1 (Code-splitting) |
| **TOTAL** | **6** | **5** | **1** |
