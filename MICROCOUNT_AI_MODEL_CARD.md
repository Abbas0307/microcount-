# MICROCOUNT AI — Model Card: YOLO11n-P2 Research Candidate
## Version 2.1.0-p2-gpu (Local RTX 4050 GPU-Trained Checkpoint)

**Model Release Date:** 2026-11-05  
**Model Type:** Convolutional Neural Network Object Detector with Stride-4 High-Resolution Detection Head  
**Primary Checkpoint:** `models/microcount_yolo11n_p2_gpu_trained.pt`  
**ONNX Export:** `models/microcount_yolo11n_p2_gpu_trained.onnx`  
**License:** Open Research Use (Non-Clinical, Non-Regulatory)  
**Governance Status:** **Research Candidate — NOT Promoted to Production**

---

## 1. Model Details

- **Architecture:** `YOLO11n-P2` (Custom microscopy adaptation based on Ultralytics YOLO11)
- **Parameters:** 2,667,216 total parameters (2,659,264 fused inference parameters)
- **Layers:** 216 layers (training graph) / 120 layers (fused inference)
- **FLOPs:** 10.5 GFLOPs at 416×416 input
- **Feature Pyramids & Strides:** 4 detection heads
  - P2 (stride 4, 104×104 feature map): specialized for particles 4–13 pixels in diameter
  - P3 (stride 8, 52×52 feature map): medium particles
  - P4 (stride 16, 26×26 feature map): coarse particles
  - P5 (stride 32, 13×13 feature map): large particles / debris aggregates
- **Canonical Classes:**
  - `0: Fibre`
  - `1: Fragment`
  - `2: Film`
  - `3: Pellet`

---

## 2. Intended Use & Scope

### In-Scope Uses
- Research exploration of high-resolution feature maps (stride-4) for optical brightfield stereomicroscopy images of water-filter membranes.
- Comparative benchmarking against standard stride-8 architectures (Candidate v3, Model B).
- Diagnostic analysis of small particle recall vs. background false-positive trade-offs.

### Out-of-Scope / Prohibited Uses
- **Autonomous regulatory or compliance water quality reporting without human expert review.**
- **Chemical polymer identification.** Optical morphology (Fibre, Fragment, Film, Pellet) does NOT determine whether a particle is polyethylene, polystyrene, PET, or non-synthetic organic debris (cotton, chitin, mineral). FTIR or Raman spectroscopy is mandatory for chemical polymer confirmation.
- Direct application to fluorescence staining (Nile Red) or darkfield illumination without domain-specific retraining.

---

## 3. Training Data Provenance & Composition

- **Dataset Identifier:** `real_with_hard_negatives_local.yaml`
- **Source:** Environmental stereomicroscopy imagery (Cornell University PEESE Group open repository) combined with certified blank membrane negative controls and wet-mount patches.
- **Split Distribution:**
  - **Train:** 84 images, 1,819 particle annotations, 28 blank background negatives. Class counts: Fibre=8, Fragment=1,546, Film=52, Pellet=213.
  - **Val:** 21 images, 68 particle annotations, 7 blank background negatives. Class counts: Fibre=0, Fragment=54, Film=5, Pellet=9.
  - **Test (Locked):** 14 images, 655 particle annotations, 0 background images. Class counts: Fibre=1, Fragment=343, Film=1, Pellet=310.
- **Leakage Controls:** 0 train/val, 0 train/test, 0 val/test overlap verified by SHA-256 image hashes.

---

## 4. Training Hardware & Configuration

- **Hardware:** NVIDIA GeForce RTX 4050 Laptop GPU (6,141 MiB VRAM, Driver 591.74, CUDA 12.4 runtime).
- **Environment:** Dedicated `venv_gpu` (Python 3.12.10, PyTorch 2.6.0+cu124, Ultralytics 8.4.202).
- **Hyperparameters:**
  - Total Epochs: 100
  - Batch size: 1
  - Image size: 416 × 416
  - Optimizer: AdamW
  - Initial learning rate ($lr_0$): 0.001
  - Final learning rate ratio ($lrf$): 0.01 (cosine annealing schedule)
  - Warmup epochs: 3.0
  - AMP (Automatic Mixed Precision): Enabled
  - Workers: 0
  - Training Duration: **834.56 seconds (13.91 minutes)**
  - Peak VRAM Allocated: 403.6 MB (Reserved: 984.0 MB)

---

## 5. Performance Evaluation

### Validation Progression (Epoch 85 vs. Epoch 100)
- **Best Checkpoint Selected:** **Epoch 85** (Ultralytics fitness = $0.1 \times \text{mAP50} + 0.9 \times \text{mAP50-95} = 0.13441$).
- Validation Metrics at Epoch 85: Precision = 57.74%, Recall = 21.61%, mAP@50 = 23.06%, mAP@50-95 = 12.37%.
- Overfitting at Epoch 100: Validation classification loss exploded from 3.428 (min at Epoch 84) to **1,106.08** at Epoch 100, dropping mAP@50 to 5.18%. Checkpoint selection at Epoch 85 successfully avoided this collapse.

### Locked Test Set Performance (14 Images, 655 Particles)

| Configuration | Conf Thresh | TP | FP | FN | Precision | Recall | F1 Score | mAP@50 | Count MAE | Count RMSE | Mean Signed Bias |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **P2 GPU (Common Low)** | 0.005 | 157 | 1,065 | 498 | 12.85% | 23.97% | 16.73% | 5.12% | 62.21 | 66.79 | +40.50 |
| **P2 GPU (Validation-Calibrated)** | 0.250 | 0 | 0 | 655 | 0.00% | 0.00% | 0.00% | 5.12% | 46.79 | 56.18 | -46.79 |
| **Candidate v3 (Common Low)** | 0.005 | 105 | 170 | 550 | 38.18% | 16.03% | 22.58% | 4.69% | 29.14 | 45.14 | -27.14 |
| **Candidate v3 (Validation-Calibrated)** | 0.040 | 22 | 16 | 633 | 57.89% | 3.36% | 6.35% | 4.69% | 44.07 | 54.34 | -44.07 |

---

## 6. Known Limitations & Failure Modes

1. **Membrane Pore False Positives:** At permissive thresholds ($\text{conf} \le 0.01$), the high-resolution P2 stride-4 head detects circular pores in 0.45 $\mu$m filter membranes as suspected small fragments, generating 1,065 false alarms on the test set.
2. **Domain-Shift Calibration Vulnerability:** A confidence threshold calibrated on validation data ($\text{conf} = 0.250$) produced 0 detections on the locked test set because test particle contrasts/features generated logits below 0.25.
3. **Pellet Class Recognition Failure:** All 310 ground-truth Pellets in the locked test set were either missed or misclassified as Fragments, revealing severe visual domain discrepancy between spherical standards in wet mounts and real environmental filter aggregates.
4. **Class Imbalance in Training Split:** Zero Fibre annotations existed in the validation split, preventing validation feedback for Fibre detection.

---

## 7. Model Governance Decision

**VERDICT: REJECTED FOR PRODUCTION PROMOTION.**  
Candidate v3 (`models/microcount_yolo_real_v3_robust.pt`) remains the locked laboratory reference standard due to superior precision (38.18% vs 12.85%) and lower counting error (MAE 29.14 vs 62.21). The P2 checkpoint is preserved as a qualified research candidate (`models/microcount_yolo11n_p2_gpu_trained.pt`, SHA-256: `4efd5cb...`).
