# MICROCOUNT AI — Final Classification Recommendations & Human-in-the-Loop Architecture

**Release:** MICROCOUNT AI v2.0.1  
**Audit Date:** November 8, 2026  
**Auditor:** Senior AI Computer-Vision Researcher & Independent Scientific Auditor  
**Status:** Frozen Academic Release with Mandatory Human-in-the-Loop Workflow

---

## 1. Authoritative Verdict on Autonomous Classification

### Can MICROCOUNT AI be trusted for fully automated four-class morphology identification?

$$\mathbf{NO.\ It\ cannot\ be\ trusted\ for\ fully\ automated\ 4\text{-}class\ classification.}$$

### Scientific Justification
1. **Severe Imbalance Collapse:** The current trained models (both Candidate v3 and Candidate P2) suffer from a $215.9 : 1$ training data imbalance favoring Fragment ($76.44\%$) over Fibre ($0.35\%$).
2. **Complete Absence of Fibre & Pellet Predictions on Validation:**
   - Candidate v3 achieved an $\text{F}_1$ of $0.000$ on Pellet and $0.000$ on Fibre.
   - Candidate P2 completely collapsed, classifying $100.0\%$ of all 325 validation detections as Fragment.
3. **Dual-Class Limitation:** While Candidate v3 demonstrates genuine discrimination between **Fragment** ($\text{F}_1 = 0.5316$, Precision $84.0\%$) and **Film** ($\text{F}_1 = 0.3810$, Recall $80.0\%$), it is functionally blind to Pellets and Fibres.
4. **Autonomous Risk:** Relying on autonomous model classifications without human verification would introduce severe scientific reporting errors, falsely inflating Fragment counts while reporting zero Fibres and zero Pellets.

---

## 2. The Human-in-the-Loop (HITL) Tripartite Architecture

To guarantee scientific integrity without invalidating the frozen model checkpoints, MICROCOUNT AI has implemented an architectural safeguard separating AI suggestions from verified scientific data:

```
+-------------------------------------------------------------------------+
|                         MICROSCOPY IMAGE UPLOAD                         |
+-------------------------------------------------------------------------+
                                     │
                                     ▼
+-------------------------------------------------------------------------+
|                  AI PROPOSAL & SCORE EXTRACTION LAYER                   |
|  - Predicts candidate bounding boxes [x1, y1, x2, y2]                    |
|  - Extracts raw sigmoid score vector: [S_fibre, S_frag, S_film, S_pellet]|
|  - Computes top score, second score, and score margin                    |
+-------------------------------------------------------------------------+
                                     │
                                     ▼
+-------------------------------------------------------------------------+
|                    AMBIGUITY & UNCERTAINTY FILTER                       |
|  IF top_score < 0.15 OR score_margin < 0.05:                            |
|     Status: "UNCLASSIFIED — HUMAN REVIEW REQUIRED"                      |
|  ELSE:                                                                  |
|     Status: "AI_PREDICTED (Tentative Proposal)"                         |
+-------------------------------------------------------------------------+
                                     │
                                     ▼
+-------------------------------------------------------------------------+
|                   AI LAB INTERACTIVE REVIEW WORKFLOW                    |
|  - Pre-Review Candidates: Displayed with 4-class score breakdown bars   |
|  - Biologist 1-Click Action:                                            |
|    [Confirm Fibre] [Confirm Fragment] [Confirm Film] [Confirm Pellet]   |
+-------------------------------------------------------------------------+
                                     │
                                     ▼
+-------------------------------------------------------------------------+
|                   FINAL CERTIFIED SCIENTIFIC EXPORT                     |
|  - Pre-Review Class Counts (AI proposals for audit trail)               |
|  - Post-Review Class Counts (ONLY human-confirmed microplastics)        |
|  - Full per-particle class scores and uncertainty metrics in CSV & COCO |
+-------------------------------------------------------------------------+
```

### Key Functional Guarantees
1. **No Silent Reclassification:** The application does not silently rewrite low-confidence proposals or force ambiguous detections into arbitrary classes.
2. **Zero Contamination of Verified Statistics:** The primary scientific summary metrics displayed in the dashboard and final reports default strictly to `post_review_class_counts`.
3. **Auditable Lineage:** Both `pre_review_class_counts` and `post_review_class_counts` are permanently logged in the API payload, CSV exports, and COCO JSON exports.

---

## 3. Strategic Roadmap for Future Development (v2.1+)

For subsequent research cycles beyond the current frozen academic release, the following three technological upgrades are formally recommended:

### 3.1 Targeted Dataset Re-Balancing & Synthetic Generation
- **Problem:** Only 9 fibres and 58 films exist across 119 images.
- **Solution:** Collect and annotate at least 300 additional high-resolution micrographs specifically targeting:
  - Textile microfibres (polyester, nylon, acrylic).
  - Microbeads and industrial pre-production pellets (polyethylene, polystyrene).
  - Use diffusion-based synthetic data generation (e.g., Stable Diffusion with ControlNet edge conditioning) to generate realistic microfibre filaments on membrane substrates with ground-truth masks.

### 3.2 Shift from Bounding Boxes to Instance Segmentation (YOLOv8-Seg)
- **Problem:** Axis-aligned bounding boxes encompass $>92\%$ empty background for diagonal fibres, causing severe feature pooling dilution.
- **Solution:** Migrate to polygonal instance segmentation masks ($\text{YOLO11-Seg}$). A polygon mask isolates only the exact pixels occupied by the thin fibre filament, completely eliminating background membrane interference during convolutional feature pooling.

### 3.3 Dual-Channel Nile Red Fluorescence Integration
- **Problem:** Brightfield 2D intensity alone cannot definitively separate translucent polymer films from water-droplet meniscus rings or spherical polymer beads from circular membrane pores.
- **Solution:** Implement automated dual-channel imaging:
  - Channel 1: Brightfield illumination for morphology and size measurements.
  - Channel 2: Nile Red fluorescence emission (green/yellow for neutral lipids and non-polar polymers like PE/PP; red for polar polymers like PET/PA).
  - Combining optical morphology with fluorescent solvatochromic spectral shifting will yield unambiguous physical-chemical microplastic identification.

---

## 4. Release Freeze Certification

- **Frozen Checkpoint Weights:** Verified intact via SHA-256 cryptographic verification.
- **Production Reference Model:** Candidate v3 (`microcount_yolo_real_v3_robust.pt`).
- **Software Safeguards:** Active in backend (`backend/main.py`), measurement analyzer (`backend/measurement.py`), and frontend UI (`src/components/AiLab.jsx`).
- **Academic Submission Readiness:** The software and its accompanying documentation provide complete, honest, and verifiable scientific disclosures.
