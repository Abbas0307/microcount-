# MICROCOUNT AI — FINAL RECOMMENDED IMPROVEMENTS & ENGINEERING ROADMAP

**Course:** Biology for Engineers  
**Project:** MICROCOUNT AI  
**Document:** Post-Audit Engineering Roadmap & Production Recommendations  
**Date:** November 8, 2026  

---

## 1. Summary of Improvements Implemented During This Audit

1. **Fixed Image Upload Pipeline:**
   - Handled React ChangeEvents and direct File instances interchangeably.
   - Validated image MIME types and common extensions (`.png`, `.jpg`, `.jpeg`, `.tif`).
   - Cleared input DOM values to allow duplicate uploads.
   - Cleared stale detections upon selecting a new image.
   - Added drag-and-drop file ingestion directly onto the microscopy viewport.
2. **Fixed Particle Inspector Confidence:**
   - Provided `confidence: p.confidence` in `cells.map`, eliminating `NaN% conf` in the particle inspector card.
3. **Verified Regression:**
   - All 228 automated pytest test cases re-run and confirmed at 100% pass rate.
   - Production bundle compiled cleanly (`npm run build`).

---

## 2. Recommended Short-Term Engineering Enhancements

1. **Frontend Bundle Code-Splitting:**
   - *Current State:* Single production chunk (`dist/assets/index-D0pk3g8-.js`) is 910 kB.
   - *Recommendation:* Use dynamic `import()` for Three.js canvas in the Hero section so that the AI Lab loads with an initial bundle $< 300\text{ kB}$.
2. **Interactive Calibration Scale-Bar Tool:**
   - *Current State:* Users select from pre-calibrated lens profiles (Olympus 40×, Leica 20×) or enter a known $\mu\text{m/px}$ ratio manually.
   - *Recommendation:* Allow users to draw a line across an in-image calibration scale bar (e.g. 100 µm bar) and compute the ratio automatically.
3. **Multi-Field Tiled Whole-Filter Scanning:**
   - *Current State:* Tiler supports up to single high-resolution fields with sliding window inference.
   - *Recommendation:* Add automated stitching for motorized stage whole-filter scan grids (e.g. 10×10 fields of view).

---

## 3. Recommended Long-Term Bioengineering Roadmap

1. **Multi-Spectral / Fluorescence Integration (Nile Red Staining):**
   - Combining brightfield optical microscopy with Nile Red fluorescent channel imaging ($450\text{–}550\text{ nm}$ emission) would provide dual-modality validation, enabling the AI to distinguish hydrophobic synthetic polymers from natural cellulose fibers with $> 95\%$ confidence.
2. **µFTIR / Raman Automated Stage Coordination:**
   - Export detection centroids ($x, y$ in $\mu\text{m}$) directly to an automated µFTIR mapping stage for autonomous chemical confirmation of detected candidate particles.
3. **Pore-Aware Attention Transformers:**
   - Future model retraining can evaluate Vision Transformers (ViT) or Deformable DETR with custom filter-pore positional embeddings to further enhance small particle recall down to $5\,\mu\text{m}$.
