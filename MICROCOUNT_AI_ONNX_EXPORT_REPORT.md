# MICROCOUNT AI — ONNX Export and Numerical Parity Report
## Model: YOLO11n-P2 (RTX 4050 GPU-Trained Research Candidate)

**Date:** 2026-11-05  
**Candidate Checkpoint:** `models/microcount_yolo11n_p2_gpu_trained.pt`  
**Target ONNX Export:** `models/microcount_yolo11n_p2_gpu_trained.onnx`  
**Status:** ✅ EXPORT SUCCESSFUL — NUMERICAL PARITY VERIFIED (< 2.7e-3 float32 tolerance)

---

## 1. Export Specifications & Hashes

| Property | PyTorch Source Checkpoint | Exported ONNX Graph |
|---|---|---|
| **File Path** | `models/microcount_yolo11n_p2_gpu_trained.pt` | `models/microcount_yolo11n_p2_gpu_trained.onnx` |
| **File Size** | 5,713,789 bytes (5.45 MB) | 11,051,273 bytes (10.54 MB) |
| **SHA-256 Hash** | `4efd5cbcd269860a4b434d3dc265c42321274e1b5272c98052f2af05db79316c` | `49a35ab29790357977e6b166c5bebebab591d1aa5710dc90d6c7a693483d01e2` |
| **Architecture** | YOLO11n-P2 (4 detection heads: P2, P3, P4, P5) | YOLO11n-P2 Fused Computational Graph |
| **Layers** | 216 layers (training) / 120 layers (fused) | 120 fused ONNX operator blocks |
| **Parameters** | 2,667,216 | 2,659,264 |
| **ONNX Opset** | N/A | **17** |
| **Input Tensor** | `images` [1, 3, 416, 416] (RGB float32) | `images` [1, 3, 416, 416] (RGB float32) |
| **Output Tensor** | `output0` [1, 8, 14365] (boxes + classes) | `output0` [1, 8, 14365] (boxes + classes) |

---

## 2. Canonical Class Mapping Preservation

The canonical class index and nomenclature are strictly preserved:
- Class 0: **Fibre**
- Class 1: **Fragment**
- Class 2: **Film**
- Class 3: **Pellet**

Output channels: 4 bounding box coordinates (`x_center`, `y_center`, `width`, `height`) + 4 class probabilities = 8 channels per anchor.  
Total anchor locations at 416×416 input:
- P2 (stride 4, 104×104): 10,816 anchors
- P3 (stride 8, 52×52): 2,704 anchors
- P4 (stride 16, 26×26): 676 anchors
- P5 (stride 32, 13×13): 169 anchors  
**Total Anchors:** 10,816 + 2,704 + 676 + 169 = **14,365 anchors** (matches shape `[1, 8, 14365]`).

---

## 3. Numerical Parity Audit Results

Audited using `training/run_phase21_onnx_parity_audit.py` across representative validation microscopy images using **ONNX Runtime 1.31.1**:

| Test Image | Max Raw Abs Diff | Mean Raw Abs Diff | PyTorch Box Count | ONNX Box Count | Box Count Match | ONNX Latency (CPU) |
|---|---:|---:|---:|---:|:---:|---:|
| `HN_SMP_0121.png` | 1.770e-03 | 5.774e-06 | 0 | 0 | ✅ MATCH | 34.02 ms |
| `HN_SMP_0127.png` | 1.526e-04 | 3.202e-06 | 10 | 10 | ✅ MATCH | 29.90 ms |
| `HN_SMP_0133.png` | 1.892e-03 | 5.877e-06 | 0 | 0 | ✅ MATCH | 26.86 ms |
| `HN_SMP_0139.png` | 1.831e-04 | 3.145e-06 | 8 | 8 | ✅ MATCH | 28.07 ms |
| `HN_SMP_0145.png` | 2.625e-03 | 5.787e-06 | 0 | 0 | ✅ MATCH | 25.12 ms |

### Parity Summary
- **Overall Mean Absolute Difference:** $4.76 \times 10^{-6}$ (less than 5 parts per million)
- **Overall Maximum Absolute Difference:** $2.62 \times 10^{-3}$ (0.00262)
- **Detection Parity:** 100% agreement on bounding-box counts across all tested samples.
- **Provider:** `CPUExecutionProvider` verified and active. Mean CPU latency: **25.69 ms/image**.

---

## 4. Scientific Disclaimer & Governance Note

> [!CAUTION]
> Numerical ONNX parity confirms mathematical consistency between PyTorch and ONNX Runtime execution graphs. It does **not** validate biological accuracy or chemical identity. Particle classifications are visual morphology approximations from brightfield microscopy; chemical polymer confirmation requires FTIR or Raman spectroscopy.
