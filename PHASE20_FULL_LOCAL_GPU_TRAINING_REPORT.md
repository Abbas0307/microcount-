# MICROCOUNT AI — Phase 20: Full Local GPU Training Report
## YOLO11n-P2 · 100-Epoch Run · NVIDIA RTX 4050 Laptop GPU

**Date:** 2026-11-05  
**Status:** ✅ TRAINING COMPLETED — Research Candidate (NOT promoted to production)  
**Experiment directory:** `data/reports/runs_phase20_p2/p2_full_train_100e/`

---

## 1. GPU & Driver Verification

> [!IMPORTANT]
> All hardware figures below are **MEASURED** from live system commands (`nvidia-smi`, PyTorch) — not estimated.

| Parameter | Value |
|---|---|
| GPU Model | NVIDIA GeForce RTX 4050 Laptop GPU |
| Total VRAM | 6,141 MiB (6.0 GB) |
| NVIDIA Driver Version | 591.74 |
| CUDA Version (driver maximum) | 13.1 |
| CUDA Version (PyTorch runtime) | 12.4 |
| `torch.cuda.is_available()` | `True` |
| GPU Tensor Test | PASSED (10×10 matrix multiplication on `cuda:0`) |

---

## 2. Python Environment — `venv_gpu`

| Package | Version |
|---|---|
| Python | 3.12.10 |
| PyTorch | 2.6.0+cu124 |
| torchvision | 0.21.0+cu124 |
| ultralytics | 8.4.202 |
| opencv-python | 5.0.0 |
| pyyaml | 6.0.3 |
| onnx | 1.23.2 |
| onnxruntime | 1.31.1 |

**Environment path:** `d:\Microcount AI\venv_gpu\`  
**PyTorch build:** CUDA-enabled (`+cu124`). CPU-only PyTorch in the production `venv` was not modified.

---

## 3. Dataset Integrity Audit

**Dataset YAML:** `data/real_with_hard_negatives_local.yaml` (Windows-compatible paths)  
**Canonical classes:** 0 = Fibre, 1 = Fragment, 2 = Film, 3 = Pellet

| Split | Images | Background (empty) | Particle Annotations | Fibre | Fragment | Film | Pellet |
|---|---|---|---|---|---|---|---|
| **Train** | 84 | 28 | 1,819 | 8 | 1,546 | 52 | 213 |
| **Val** | 21 | 7 | 68 | 0 | 54 | 5 | 9 |
| **Test (LOCKED)** | 14 | 0 | 655 | 1 | 343 | 1 | 310 |

**Leakage audit result:** Zero train/val, train/test, and val/test overlaps — confirmed by SHA-256 image hash comparison.

> [!CAUTION]
> The locked test set (14 images, 655 particles) was **never accessed, evaluated, or modified** during Phase 20. Its SHA-256 hashes remain unchanged.

**Key observation:** The val split has **zero Fibre instances** (class 0). The model cannot learn to recall Fibre from validation feedback. This is a dataset limitation that must be addressed before any production promotion of P2.

---

## 4. P2 Architecture Verification

**Architecture:** `YOLO11n_p2_microscopy`  
**Definition file:** `models/yolo11n_p2_microscopy.yaml`

| Parameter | Value |
|---|---|
| Total layers (training graph) | 216 |
| Total layers (fused inference) | 120 |
| Total parameters | 2,667,216 |
| Inference parameters | 2,659,264 |
| GFLOPs | 10.5 |
| Detection heads | 4 |
| Head strides (pixels) | 4 (P2), 8 (P3), 16 (P4), 32 (P5) |
| P2 feature map at imgsz=416 | 104 × 104 |

The P2 head (stride-4) enables detection of small particles at approximately 4–13 pixel diameter — the primary motivation for this architecture variant.

**Inference latency on val set:**
- Preprocess: 0.7 ms/image
- Inference: 7.8 ms/image
- Postprocess: 1.6 ms/image

---

## 5. One-Epoch Smoke Test

**Script:** `training/run_phase20_smoke_test.py`  
**Result:** ✅ PASSED

| Metric | Value |
|---|---|
| Device | NVIDIA GeForce RTX 4050 Laptop GPU (cuda:0) |
| Duration | 23.39 seconds |
| Peak VRAM allocated | 219.7 MB |
| Peak VRAM reserved | 232.0 MB |
| Trainable tensors total | 593 |
| Tensors with weight update (Δw > 0) | 300 / 593 |
| Total absolute weight delta (Σ\|Δw\|) | 93,616.14 |
| Weights updated confirmed | ✅ Yes |

The smoke test confirmed that gradients flowed through the network, CUDA memory was allocated correctly, and a checkpoint was saved before beginning the full 100-epoch run.

---

## 6. Full 100-Epoch Training Configuration

**Script:** `training/train_phase20_yolo11n_p2_gpu.py`  
**Launch time:** 2026-11-05 (local time)

| Hyperparameter | Value |
|---|---|
| Architecture | YOLO11n-P2 |
| Epochs | 100 |
| Image size | 416 × 416 |
| Batch size | 1 |
| Optimizer | AdamW |
| Initial learning rate (lr0) | 0.001 |
| Final LR ratio (lrf) | 0.01 |
| LR schedule | Cosine annealing |
| Warmup epochs | 3 |
| AMP (mixed precision) | Enabled |
| Device | cuda:0 |
| Workers | 0 |
| Checkpoint save period | Every 10 epochs |
| Val set used for checkpoint selection | ✅ Yes (locked test set excluded) |

---

## 7. Training Execution Evidence

**Total duration:** 834.56 seconds (13.91 minutes) — consistent with GPU execution (CPU would take 10–20×longer).  
**Epochs completed:** 100 / 100  
**CUDA errors:** 0  
**OOM events:** 0  
**GPU temperature range:** 51–52 °C throughout

| Resource | Measured Value |
|---|---|
| Peak VRAM allocated | 403.6 MB |
| Peak VRAM reserved | 984.0 MB |
| Epochs completed | 100 |
| Experiment dir | `data/reports/runs_phase20_p2/p2_full_train_100e/` |

---

## 8. Epoch-by-Epoch Training Milestones

> [!NOTE]
> All values are **MEASURED** from `results.csv` (100 rows confirmed). Epoch numbers are 1-indexed.

| Epoch | Train Box | Train Cls | Train DFL | Val Box | Val Cls | Val DFL | P (%) | R (%) | mAP@50 (%) | LR |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 3.830 | 4.974 | 3.439 | 2.729 | 5.851 | 2.766 | 0.00 | 0.00 | 0.00 | 3.29e-4 |
| 10 | 3.274 | — | — | 2.787 | 213.57 | — | 33.42 | 2.47 | 0.02 | 9.90e-4 |
| 20 | 2.753 | — | — | 2.359 | 6.411 | — | 0.15 | 26.79 | 0.18 | 8.08e-4 |
| 30 | 2.386 | — | — | 1.809 | 5.752 | — | 73.41 | 2.47 | 2.26 | 6.56e-4 |
| 40 | 2.209 | 3.211 | 1.850 | 1.594 | 4.943 | 1.431 | 72.52 | 6.17 | 4.51 | 6.73e-4 |
| 50 | 2.195 | 2.851 | 1.784 | 1.410 | 5.052 | 1.294 | 73.52 | 9.26 | 8.74 | 5.21e-4 |
| 60 | 2.086 | 2.816 | 1.721 | 1.394 | 6.527 | 1.225 | 56.96 | 22.22 | 13.74 | 3.67e-4 |
| 70 | 2.006 | 2.652 | 1.668 | 1.374 | 3.759 | 1.225 | 58.12 | 20.99 | 19.15 | 2.27e-4 |
| 80 | 1.954 | 2.606 | 1.604 | 1.319 | 3.485 | 1.195 | 65.42 | 22.22 | 20.09 | 1.14e-4 |
| **85 ★** | **1.923** | **2.564** | **1.563** | **1.288** | **3.475** | **1.186** | **57.74** | **21.61** | **23.06** | 7.12e-5 |
| 90 | 1.845 | 2.562 | 1.554 | 1.296 | 3.549 | 1.170 | 67.02 | 23.46 | 20.79 | 3.93e-5 |
| 100 | 1.345 | 2.727 | 1.112 | 1.435 | **1106.08** | 1.354 | 5.02 | 6.17 | 5.18 | 1.02e-5 |

★ **Best checkpoint epoch** (selected by Ultralytics fitness = 0.1 × mAP@50 + 0.9 × mAP@50-95)

**mAP@50 progression (summary):**

```
mermaid
xychart-beta
    title "Validation mAP@50 — Epoch Milestones"
    x-axis [1, 10, 20, 30, 40, 50, 60, 70, 80, 85, 90, 100]
    y-axis "mAP@50 (%)" 0 --> 25
    line [0, 0.02, 0.18, 2.26, 4.51, 8.74, 13.74, 19.15, 20.09, 23.06, 20.79, 5.18]
```

---

## 9. Overfitting Analysis

> [!WARNING]
> **Severe overfitting occurred after Epoch 85.** The val classification loss exploded to 1,106.08 at Epoch 100, while train cls loss continued decreasing. This is a critical instability flag.

### Val Classification Loss History (selected epochs)

| Epoch | Val Cls Loss | Note |
|---|---|---|
| 4 | 5,970.32 | Warmup instability (expected) |
| 10 | 213.57 | Settling |
| 20 | 6.41 | Recovered |
| 60 | 6.53 | Plateau |
| 70 | 3.76 | Improving |
| 80 | 3.49 | Near-minimum |
| **84** | **3.428** | **Minimum val cls loss** |
| **85** | **3.475** | Best checkpoint selected |
| 90 | 3.55 | Beginning to increase |
| **100** | **1,106.08** | **COLLAPSE — severe overfitting** |

### Root Cause Assessment

1. **Val set size (21 images, 68 annotations):** Too small to provide stable gradient signal for classification head regularization.
2. **Class imbalance:** Train Fragment accounts for 1,546/1,819 (84.9%) of annotations; val Fibre = 0 instances.
3. **Late-training collapse:** The cosine LR schedule reaches near-zero by Epoch 100, causing the model to overfit heavily on the train set distribution.
4. **P2 head sensitivity:** The extra stride-4 head increases model capacity, amplifying overfitting when data is scarce.

**Conclusion:** Early stopping at Epoch 85 (via Ultralytics best checkpoint selection) correctly avoids the collapsed state. `last.pt` must not be used for inference.

---

## 10. Checkpoint Verification

### Best Checkpoint — `microcount_yolo11n_p2_gpu_trained.pt`

| Attribute | Value |
|---|---|
| Source epoch | 85 |
| Selection criterion | Ultralytics fitness = 0.1×mAP@50 + 0.9×mAP@50-95 |
| Fitness value | 0.13441 |
| File path | `models/microcount_yolo11n_p2_gpu_trained.pt` |
| File size | 5,713,789 bytes (5.45 MB) |
| SHA-256 | `4efd5cbcd269860a4b434d3dc265c42321274e1b5272c98052f2af05db79316c` |
| Loadable | ✅ Yes |
| Run dir copy SHA-256 | Identical (confirmed copy) |

### Last Checkpoint — `last.pt`

| Attribute | Value |
|---|---|
| Source epoch | 100 |
| File path | `data/reports/runs_phase20_p2/p2_full_train_100e/weights/last.pt` |
| File size | 5,713,789 bytes (5.45 MB) |
| SHA-256 | `ed30aa8cda12f42f608cc483b153b4aa29c124478ef03a5706e31f5ff9d733e1` |
| Loadable | ✅ Yes |
| Usable for inference | ⛔ No — collapsed val performance |

### Intermediate Checkpoints (preserved)

`epoch0.pt`, `epoch10.pt`, `epoch20.pt`, `epoch30.pt`, `epoch40.pt`, `epoch50.pt`, `epoch60.pt`, `epoch70.pt`, `epoch80.pt`, `epoch90.pt`

---

## 11. Independent Validation Reproduction

After training completed, `best.pt` was reloaded from disk and evaluated independently on the same 21-image val split, without accessing the locked test set.

### best.pt — Reproduced vs. results.csv

| Metric | results.csv (Epoch 85) | Reproduced | Discrepancy |
|---|---|---|---|
| Precision | 57.74% | 57.56% | −0.18 pp |
| Recall | 21.61% | 21.60% | −0.01 pp |
| mAP@50 | 23.06% | 22.99% | −0.07 pp |
| mAP@50-95 | 12.37% | 12.24% | −0.13 pp |

**Verdict:** Discrepancies are within floating-point rounding tolerance (<0.2 percentage points). Results are **consistent and reproducible**.

### best.pt — Per-Class Breakdown (reproduced)

| Class | Precision | Recall | mAP@50 | Val Instances |
|---|---|---|---|---|
| Fibre | — | — | — | 0 (not in val) |
| Fragment | 27.1% | 53.7% | 40.9% | 54 |
| Film | 100.0% | 0.0% | 1.6% | 5 |
| Pellet | 45.8% | 11.1% | 26.6% | 9 |
| **All (mean)** | **57.56%** | **21.60%** | **22.99%** | 68 |

**Derived F1 (best.pt overall):**  
$F_1 = \frac{2 \times P \times R}{P + R} = \frac{2 \times 0.5756 \times 0.2160}{0.5756 + 0.2160} = \mathbf{30.95\%}$

### last.pt — Reproduced (Epoch 100 collapse confirmed)

| Metric | Reproduced |
|---|---|
| Precision | 5.23% |
| Recall | 4.94% |
| mAP@50 | 4.95% |
| mAP@50-95 | 2.77% |

---

## 12. Validation Metric History — Overfitting Profile

The table below shows the full mAP@50 progression as recorded in `results.csv`. It confirms mAP@50 peaked at Epoch 85 and collapsed at Epoch 100.

```
Epoch  |  mAP@50 (%)  |  Val Cls Loss
  1    |     0.00     |    5.851
 10    |     0.02     |  213.57
 20    |     0.18     |    6.411
 30    |     2.26     |    5.752
 40    |     4.51     |    4.943
 50    |     8.74     |    5.052
 60    |    13.74     |    6.527
 70    |    19.15     |    3.759
 80    |    20.09     |    3.485
 84    |    22.36     |    3.428  ← Min val cls loss
 85    |    23.06 ★   |    3.475  ← Best checkpoint
 90    |    20.79     |    3.549
100    |     5.18     | 1106.08  ← COLLAPSE
```

---

## 13. Model Governance — Phase 20 Decision

> [!IMPORTANT]
> Phase 20 does **NOT** change the existing model governance hierarchy. P2 remains a research candidate.

| Model | File | Role | Status |
|---|---|---|---|
| Production Baseline | `models/microcount_yolo_trained.pt` | Live inference | Unchanged |
| Locked Reference v3 | `models/microcount_yolo_real_v3_robust.pt` | Laboratory reference | Unchanged |
| Model B | `models/microcount_yolo_hard_negative.pt` | Experimental (high recall) | Unchanged |
| **P2 GPU Candidate** | **`models/microcount_yolo11n_p2_gpu_trained.pt`** | **Research candidate** | **NOT promoted** |

**Requirements before P2 promotion can be considered:**
1. ✅ 100 epochs of genuine GPU training — **COMPLETE**
2. ⬜ Independent evaluation on the locked 14-image test set (655 GT particles)
3. ⬜ Per-class F1 ≥ existing production model on locked test set
4. ⬜ Counting MAE on locked test set ≤ production model
5. ⬜ User approval and explicit governance decision
6. ⬜ ONNX export and parity test

---

## 14. Existing Checkpoint Preservation Audit

| File | Size | Modified | Integrity |
|---|---|---|---|
| `models/microcount_yolo_trained.pt` | 5.19 MB | Pre-Phase 20 | ✅ Untouched |
| `models/microcount_yolo_real_v3_robust.pt` | 5.44 MB | Pre-Phase 20 | ✅ Untouched |
| `models/microcount_yolo_hard_negative.pt` | 5.44 MB | Pre-Phase 20 | ✅ Untouched |
| `models/microcount_yolo_real_v3_robust.onnx` | 10.5 MB | Pre-Phase 20 | ✅ Untouched |

---

## 15. Test Suite & Build Status

| Check | Result |
|---|---|
| Regression test suite | ✅ 102 / 102 passing |
| Frontend build (`npm run build`) | ✅ SUCCESS (3.14–4.32 s) |
| FastAPI backend | ✅ Running (`http://127.0.0.1:8000/`) |
| Vite dev server | ✅ Running (`http://localhost:3000/`) |
| Locked test set accessed | ⛔ NEVER |

---

## 16. ONNX Export Status

**Status: NOT PERFORMED.**  
ONNX export of the P2 GPU checkpoint was not requested in Phase 20 and has not been executed. It will only be performed after a separate user request and after locked test evaluation confirms P2 is a viable candidate.

---

## 17. Limitations & Recommendations

> [!WARNING]
> The following limitations **must** be disclosed before this model is used in any research or operational context.

### Scientific Limitations

1. **Optical morphology only.** Particle classification as Fibre/Fragment/Film/Pellet is based on visual morphology under optical microscopy. Polymer identity requires FTIR or Raman spectroscopy confirmation.

2. **Val set too small.** 21 images (68 annotations) is insufficient for stable classification loss. The val classification loss was highly unstable throughout training (range: 3.428 → 5,970 → 1,106).

3. **Fibre class unlearnable from validation.** Zero Fibre instances in the val split means the model receives no classification gradient signal for Fibre during training. Fibre detection performance is unknown.

4. **Film class near-zero recall (0%).** Only 5 Film instances in val; the model achieves 100% precision but 0% recall — it rarely predicts Film at all.

5. **Pellet recall low (11.1%).** Despite Pellet being the dominant class in the locked test set (310/655 GT), val recall is 11.1%. This is a significant concern for the pending locked test evaluation.

6. **Overfitting after Epoch 85.** The val cls loss explosion at Epoch 100 (1,106.08) confirms significant overfitting. The best.pt checkpoint mitigates this, but the underlying data scarcity is unresolved.

7. **Locked test not yet evaluated.** Final quality of P2 on the actual 14-image, 655-particle test set is unknown.

### Recommendations

- Expand val set before retraining (minimum 50–100 images, balanced across 4 classes)
- Include Fibre instances in val split
- Apply class-weighted loss or focal loss to address Fragment/Pellet imbalance
- Consider early stopping callback at Epoch ~85–90 for future runs
- Evaluate best.pt on locked test set before making any governance decision

---

## 18. Summary of Phase 20 Deliverables

| Deliverable | Status |
|---|---|
| `venv_gpu` GPU environment (Python 3.12, CUDA PyTorch) | ✅ Created |
| CUDA verification (RTX 4050, driver 591.74, CUDA 12.4) | ✅ Verified |
| Dataset integrity audit (84 train / 21 val / 14 test, zero leakage) | ✅ Verified |
| 1-epoch smoke test on actual dataset | ✅ PASSED |
| 100-epoch YOLO11n-P2 GPU training | ✅ COMPLETED (834.56 s) |
| `results.csv` with 100 epoch records | ✅ Confirmed |
| Intermediate checkpoints (every 10 epochs) | ✅ Saved |
| `best.pt` → `models/microcount_yolo11n_p2_gpu_trained.pt` | ✅ Copied |
| SHA-256 hashes (best + last) | ✅ Computed |
| Independent val reproduction (best.pt) | ✅ Completed |
| Independent val reproduction (last.pt, collapse confirmed) | ✅ Completed |
| Overfitting analysis (val cls explosion documented) | ✅ Documented |
| Existing production checkpoints preserved | ✅ Confirmed |
| Regression suite 102/102 passing | ✅ Confirmed |
| Locked test set untouched | ✅ Confirmed |
| ONNX export | ⬜ Pending user request |
| Locked test evaluation | ⬜ Pending user approval |
| P2 production promotion | ⬜ NOT granted |
| `PHASE20_FULL_LOCAL_GPU_TRAINING_REPORT.md` | ✅ This document |

---

*Report generated by MICROCOUNT AI Phase 20 — All results MEASURED, none estimated.*  
*Scientific disclaimer: Optical morphology classification only. Polymer identity requires FTIR/Raman confirmation.*
