# MICROCOUNT AI — Final Model Governance and Qualification Standard
## Phase 21: Model Portfolio Qualification, Registry Status & Promotion Decision

**Document Version:** 2.1.0  
**Effective Date:** 2026-11-05  
**Governance Scope:** MICROCOUNT AI Deep Learning Model Portfolio

---

## 1. Executive Governance Summary

Following the completion of the 100-epoch local NVIDIA RTX 4050 GPU training run (Phase 20) and the fair, independent evaluation of all candidate architectures across the 14 locked test images (655 ground truth particles, Phase 21), this document establishes the authoritative operational governance hierarchy for all model checkpoints.

Under strict scientific controls:
- **No model is promoted to production.** The current demonstration baseline (`microcount_yolo_trained.pt`) is retained for user-interface demonstration purposes with explicit synthetic baseline disclaimers.
- **Candidate v3 (`microcount_yolo_real_v3_robust.pt`) is formally designated as the Locked Laboratory Reference Standard.**
- **The Phase 20/21 YOLO11n-P2 GPU model (`microcount_yolo11n_p2_gpu_trained.pt`) is qualified as an Experimental Research Candidate.** It is NOT approved for production deployment.
- **Model B (`microcount_yolo_hard_negative.pt`) is retained as an Experimental High-Recall Reference.**

---

## 2. Authoritative Model Registry & Cryptographic Ledger

| Role | Checkpoint Filename | SHA-256 Hash | Model Version | Architecture | Status |
|---|---|---|---|---|---|
| **Production Baseline** | `microcount_yolo_trained.pt` | `b12d88020b812bb54a5a81244961e9771034ceadbfab6d38bf26a3bec03bfd7a` | `1.1.0-trained` | YOLO11-Nano (2.58M params, 100 layers) | Active Demonstration Baseline |
| **Locked Lab Reference** | `microcount_yolo_real_v3_robust.pt` | `099083f38e9e7b59e0b7bfd59037082856d07aae85aa4167c743d744e5c376d3` | `1.4.0-real-robust` | YOLO11-Nano (2.58M params, 100 layers) | Locked Laboratory Reference Standard |
| **Experimental High-Recall** | `microcount_yolo_hard_negative.pt` | `9fb1b3d93ac6d976d79022da5f057ef9a2e280f699a00ddc036323ec888cd255` | `1.5.0-hard-neg` | YOLO11-Nano (2.58M params, 100 layers) | Preserved Experimental Reference |
| **Qualified Research Candidate** | `microcount_yolo11n_p2_gpu_trained.pt` | `4efd5cbcd269860a4b434d3dc265c42321274e1b5272c98052f2af05db79316c` | `2.1.0-p2-gpu` | YOLO11n-P2 (2.66M params, 120 layers fused) | Research Candidate (NOT Promoted) |
| **ONNX Research Graph** | `microcount_yolo11n_p2_gpu_trained.onnx` | `49a35ab29790357977e6b166c5bebebab591d1aa5710dc90d6c7a693483d01e2` | `2.1.0-p2-gpu` | ONNX Opset 17 Graph | Verified Numerical Parity (<2.7e-3) |

---

## 3. Scientific Promotion Criteria Audit

To be promoted to production, a candidate model was required to satisfy the following five quantitative criteria on the locked test set (14 images, 655 particles):

| Criterion | Requirement | Candidate v3 Performance | P2 GPU Best Performance | Satisfied by P2? |
|---|---|---:|---:|:---:|
| **1. Genuine GPU Training** | 100 epochs on CUDA hardware with non-zero weight delta and gradient flow | N/A (Phase 9/15 training) | ✅ 100 epochs, 834.56s on RTX 4050, $\Delta w = 93,616$ | **YES** |
| **2. Detection Precision** | Test precision $\ge$ Candidate v3 (38.18% at conf=0.005) | **38.18%** | 12.85% | ❌ **FAIL** (3× lower precision) |
| **3. Detection F1 Score** | Test F1 $\ge$ Candidate v3 (22.58% at conf=0.005) | **22.58%** | 16.73% | ❌ **FAIL** |
| **4. Particle Counting Error** | Test MAE $\le$ Candidate v3 (29.14 particles/image) | **29.14** | 62.21 | ❌ **FAIL** (2.1× higher error) |
| **5. False Positive Suppression** | Total test false alarms $\le$ Candidate v3 (170 FPs) | **170** | 1,065 | ❌ **FAIL** (6.3× more false alarms) |

### Governance Finding
While YOLO11n-P2 achieved a higher global mAP@50 (5.12% vs. 4.69% for v3), its high false-positive rate (1,065 false alarms) and lower operational precision disqualify it from replacing Candidate v3 as the primary reference standard, and prevent any production promotion.

---

## 4. Production Safeguards & Operational Policy

1. **Human-in-the-Loop Requirement:** All detections produced by any model in the MICROCOUNT AI suite require visual human biologist confirmation. No autonomous release of particle counts is permitted.
2. **Spectroscopic Disclaimer:** Optical microscopy categorizes particles into morphological classes (Fibre, Fragment, Film, Pellet) based on geometry and visual texture. **It cannot verify chemical polymer identity.** FTIR or Raman spectroscopy is mandatory for regulatory polymer identification.
3. **Calibrated Measurement Safeguard:** Pixel lengths are converted to micrometres ($\mu\text{m}$) only when a verified spatial calibration factor (e.g., $1.85\ \mu\text{m}/\text{px}$) is present. If missing, measurements are flagged as uncalibrated.
4. **Volume Concentration Safeguard:** Particles per litre are never reported unless the filtration volume (L) and filter active area ($\text{mm}^2$) have been logged by the operator.
