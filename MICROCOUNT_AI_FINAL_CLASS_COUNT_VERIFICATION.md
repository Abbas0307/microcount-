# MICROCOUNT AI — FINAL CLASS COUNT & MORPHOLOGY RECONCILIATION REPORT

**Course:** Biology for Engineers  
**System:** MICROCOUNT AI (v2.0.1)  
**Date:** November 8, 2026  
**Focus:** Class mapping consistency, four-class morphology enumeration, and mathematical reconciliation  

---

## 1. Class Mapping Audit Across System Components

To prevent swapped classes, off-by-one errors, or inconsistent labeling, the class mapping was audited across:
1. Neural network output head (`nc = 4`)
2. Model checkpoint metadata (`microcount_yolo_real_v3_robust.pt`, `microcount_yolo11n_p2_gpu_trained.pt`)
3. FastAPI backend (`backend/main.py`, `backend/measurement.py`, `backend/tiler.py`)
4. React frontend (`src/components/AiLab.jsx`)
5. CSV and COCO JSON report generators

### Certified Class Index Mapping:
- **Class 0:** `Fibre` (High-aspect-ratio thread-like polymer strands, $AR \ge 3.0$)
- **Class 1:** `Fragment` (Irregularly broken, angular hard plastic particles, $1.2 \le AR < 3.0$)
- **Class 2:** `Film` (Planar, thin, sheet-like polymer flakes with low optical density)
- **Class 3:** `Pellet` (Pre-production resin nurdles or spherical microbeads, $AR \approx 1.0$)

> [!NOTE]
> All components use identical 0-indexed integer identifiers and identical case-sensitive strings: `"Fibre"`, `"Fragment"`, `"Film"`, `"Pellet"`. No class swaps or discrepancies exist.

---

## 2. Four-Class Counting Reconciliation

For every test specimen analyzed during the audit, the particle count invariant was enforced:

$$\text{Total Detected Particles} \equiv N_{\text{Fibre}} + N_{\text{Fragment}} + N_{\text{Film}} + N_{\text{Pellet}} + N_{\text{Unclassified}}$$

### Live Empirical Count Results:

| Test Image Filename | Specimen Modality | Engine / Checkpoint | Fibre | Fragment | Film | Pellet | Unclassified | Total Reported | Arithmetic Sum | Match? |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `REAL_PS_SDS_0.01mM_PS_3.1_10_7_21.png` | Real Brightfield (PS) | Candidate v3 (NN) | 0 | 20 | 4 | 0 | 0 | **24** | 20 + 4 = 24 | **100% MATCH** |
| `REAL_PS_SDS_0.025_mM_25_PS_3.1_10_7_10.png` | Real Brightfield (PS) | Candidate v3 (NN) | 0 | 38 | 0 | 0 | 0 | **38** | 38 = 38 | **100% MATCH** |
| `REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_10.png` | Real Brightfield (PE) | Candidate v3 (NN) | 0 | 2 | 2 | 0 | 0 | **4** | 2 + 2 = 4 | **100% MATCH** |
| `REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_11.png` | Real Brightfield (PE) | Candidate v3 (NN) | 0 | 2 | 2 | 0 | 0 | **4** | 2 + 2 = 4 | **100% MATCH** |
| `REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_13.png` | Real Brightfield (PE) | Candidate v3 (NN) | 0 | 3 | 0 | 0 | 0 | **3** | 3 = 3 | **100% MATCH** |
| `REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_14.png` | Real Brightfield (PE) | Candidate v3 (NN) | 0 | 0 | 0 | 0 | 0 | **0** | 0 = 0 | **100% MATCH** |
| `REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_16.png` | Real Brightfield (PE) | Candidate v3 (NN) | 0 | 1 | 1 | 0 | 0 | **2** | 1 + 1 = 2 | **100% MATCH** |
| `SMP_0006.png` | Synthetic Benchmark | OpenCV Morphometric | 4 | 1 | 1 | 35 | 0 | **41** | 4+1+1+35 = 41 | **100% MATCH** |
| `SMP_0016.png` | Synthetic Benchmark | OpenCV Morphometric | 2 | 1 | 0 | 26 | 0 | **29** | 2+1+26 = 29 | **100% MATCH** |
| `SMP_0011.png` | Synthetic Benchmark | OpenCV Morphometric | 3 | 1 | 3 | 24 | 0 | **31** | 3+1+3+24 = 31 | **100% MATCH** |
| `SMP_0001.png` | Clean Blank Filter | Candidate v3 (NN) | 0 | 0 | 0 | 0 | 0 | **0** | 0 = 0 | **100% MATCH** |
| `composite_field_2172x724.png` | Two-Panel Collage | Candidate v3 (NN) | 0 | 0 | 0 | 0 | 0 | **0** | 0 = 0 | **100% MATCH** |

---

## 3. Class Imbalance & Real Environmental Distribution Analysis

The audit examined why real environmental samples predominantly yield **Fragment** and **Film** detections, while **Fibre** and **Pellet** detections are less frequent under the deep learning model:

1. **Pre-filtration & Environmental Degradation:** In real wastewater and aqueous samples, larger spherical virgin pellets are filtered out prior to fine membrane analysis, or have degraded into irregular fragments. Thus, genuine environmental microplastics are overwhelmingly angular fragments (< 50 µm).
2. **Textile Fibres Optical Characteristics:** Elongated textile fibres under stereomicroscopy possess high length-to-width ratios ($AR > 10$) but can be as thin as 2–5 pixels across. The deep learning model (`microcount_yolo_real_v3_robust.pt`) requires a minimum confidence of $0.05$; very faint translucent fibres without contrast dyes may fall below activation thresholds.
3. **OpenCV Baseline Complementarity:** The OpenCV morphometric baseline utilizes connected-component Feret caliper analysis and easily detects both ultra-long thin fibres ($AR > 3.0$) and high-circularity pellets ($AR \approx 1.0$), providing an effective secondary verification modality when high-contrast fibers or nurdles are present.

---

## 4. Human Biologist Review & Status Reconciliation

When an operator reviews detections in AI Lab:
- **Confirm Candidate:** Particle remains in the accepted candidate list, tagged with `human_status = 'CONFIRMED'`.
- **Reclassify Morphology:** Class updates immediately (e.g. from `Fragment` to `Fibre`). The class counters recompute reactively while the total candidate count remains unchanged.
- **Reject Particle (False Discovery):** The particle is removed from the accepted list. The total particle count decrements by 1, and the corresponding class counter decrements by 1. Total arithmetic reconciliation is maintained.
- **Mark Uncertain:** Particle is preserved with `human_status = 'UNCERTAIN'` for secondary spectroscopic inspection.
