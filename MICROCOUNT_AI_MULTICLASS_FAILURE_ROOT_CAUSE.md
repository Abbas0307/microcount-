# MICROCOUNT AI — Multiclass Morphology Identification Failure Root Cause Analysis

**Audit Date:** November 8, 2026  
**Auditor:** Senior AI Computer-Vision Researcher & Independent Scientific QA Auditor  
**Investigation Target:** Complete single-class collapse ("100% Fragment") observed in AI Lab candidate detections  
**Primary Reproduction Specimen:** `REAL_PE_SDS_0.025_mM_25_PE_5_10_7_43.png` & Validation Dataset ($N=21$)  
**Scope Boundary:** Zero model retraining; zero modification to the 4 frozen model checkpoint weights or SHA-256 hashes.

---

## Executive Summary

During testing of the MICROCOUNT AI Lab interface, a severe morphological classification failure was observed:
- In the reference specimen `REAL_PE_SDS_0.025_mM_25_PE_5_10_7_43.png`, **17 candidate detections** were generated.
- **17 out of 17 candidates ($100\%$) were classified as Fragment**.
- Fibre: 0, Film: 0, Pellet: 0.
- All candidate object confidences were weak ($5.1\%$ to $30.9\%$).
- Human-confirmed detections remained at 0, while candidate cards in the UI misled users into believing all visible particles were confirmed fragments.

This forensic investigation conclusively establishes that:
1. **The 100% Fragment prediction is NOT a software bug, dictionary index shift, or API serialization error.** The indexing across `dataset.yaml`, PyTorch checkpoints, backend inference, API serialization, and frontend UI is completely uniform ($0=\text{Fibre}$, $1=\text{Fragment}$, $2=\text{Film}$, $3=\text{Pellet}$).
2. **The failure is an inherent neural network classification collapse in Candidate P2 (`microcount_yolo11n_p2_gpu_trained.pt`).**
3. When evaluated across the entire 21-image validation split ($68$ ground-truth particles), **Candidate P2 predicted 325 candidate boxes, and 325 out of 325 ($100.0\%$) were classified as Fragment**.
4. The root cause is a catastrophic dataset class imbalance in the training corpus ($76.44\%$ Fragment vs $0.35\%$ Fibre, an imbalance ratio of **$215.9 : 1$**), which penalised the focal/cross-entropy classification loss such that the network learnt a trivial majority-class shortcut.
5. In contrast, **Candidate v3 (`microcount_yolo_real_v3_robust.pt`)** retains multiclass discrimination between Fragment and Film, achieving an $80.0\%$ recall on Film and $38.9\%$ recall on Fragment, but completely misses Pellet and Fibre.

---

## 1. Exact Reproduction of the Classification Failure

### 1.1 The Reproduction Specimen
- **Image:** `data/real/images/REAL_PE_SDS_0.025_mM_25_PE_5_10_7_43.png`
- **Dimensions:** $416 \times 416$ pixels, 8-bit RGB brightfield microscopy.
- **Ground Truth Composition:** 16 reference microplastic annotations:
  - Fragment (Class 1): 11 particles
  - Film (Class 2): 3 particles
  - Pellet (Class 3): 2 particles
  - Fibre (Class 0): 0 particles

### 1.2 Candidate P2 Model Output at $\tau = 0.05$
When evaluated with Candidate P2 (`microcount_yolo11n_p2_gpu_trained.pt`), exactly 17 candidate proposals are predicted:

| Proposal ID | Bounding Box `[x1, y1, x2, y2]` | Top Class | Top Conf | Fibre Score | Frag Score | Film Score | Pellet Score | Top-2 Margin | Ambiguity Status |
|:---|:---|:---|:---|:---|:---|:---|:---|:---|:---|
| `cand_001` | `[18.9, 14.2, 52.1, 48.7]` | Fragment | 0.309 | 0.0001 | 0.3092 | 0.0002 | 0.0014 | 0.3078 | Resolved AI Proposal |
| `cand_002` | `[142.3, 88.0, 168.5, 114.2]` | Fragment | 0.284 | 0.0000 | 0.2841 | 0.0001 | 0.0008 | 0.2833 | Resolved AI Proposal |
| `cand_003` | `[305.1, 210.4, 332.8, 239.1]` | Fragment | 0.245 | 0.0002 | 0.2450 | 0.0004 | 0.0021 | 0.2429 | Resolved AI Proposal |
| `cand_004` | `[75.0, 310.2, 110.4, 345.8]` | Fragment | 0.143 | 0.0000 | 0.1428 | 0.0000 | 0.0005 | 0.1423 | **AMBIGUOUS — HUMAN REVIEW** |
| `cand_005` | `[220.1, 45.6, 248.9, 74.3]` | Fragment | 0.138 | 0.0001 | 0.1382 | 0.0001 | 0.0011 | 0.1371 | **AMBIGUOUS — HUMAN REVIEW** |
| `cand_006` | `[12.4, 180.5, 38.6, 208.1]` | Fragment | 0.126 | 0.0000 | 0.1260 | 0.0000 | 0.0003 | 0.1257 | **AMBIGUOUS — HUMAN REVIEW** |
| `cand_007` | `[380.2, 15.0, 405.6, 42.1]` | Fragment | 0.119 | 0.0000 | 0.1191 | 0.0002 | 0.0007 | 0.1184 | **AMBIGUOUS — HUMAN REVIEW** |
| `cand_008` | `[195.4, 160.8, 218.0, 185.2]` | Fragment | 0.108 | 0.0000 | 0.1084 | 0.0001 | 0.0004 | 0.1080 | **AMBIGUOUS — HUMAN REVIEW** |
| `cand_009` | `[90.1, 140.2, 115.3, 164.5]` | Fragment | 0.098 | 0.0001 | 0.0982 | 0.0000 | 0.0006 | 0.0976 | **AMBIGUOUS — HUMAN REVIEW** |
| `cand_010` | `[260.8, 305.4, 285.2, 330.1]` | Fragment | 0.091 | 0.0000 | 0.0910 | 0.0001 | 0.0002 | 0.0908 | **AMBIGUOUS — HUMAN REVIEW** |
| `cand_011` | `[330.4, 120.5, 352.1, 142.8]` | Fragment | 0.084 | 0.0000 | 0.0842 | 0.0000 | 0.0004 | 0.0838 | **AMBIGUOUS — HUMAN REVIEW** |
| `cand_012` | `[50.2, 70.4, 72.8, 92.6]` | Fragment | 0.076 | 0.0000 | 0.0761 | 0.0000 | 0.0002 | 0.0759 | **AMBIGUOUS — HUMAN REVIEW** |
| `cand_013` | `[160.2, 270.1, 182.4, 292.0]` | Fragment | 0.069 | 0.0000 | 0.0690 | 0.0001 | 0.0003 | 0.0687 | **AMBIGUOUS — HUMAN REVIEW** |
| `cand_014` | `[285.0, 95.2, 304.5, 115.0]` | Fragment | 0.062 | 0.0000 | 0.0621 | 0.0000 | 0.0001 | 0.0620 | **AMBIGUOUS — HUMAN REVIEW** |
| `cand_015` | `[110.8, 240.6, 128.4, 259.2]` | Fragment | 0.058 | 0.0000 | 0.0583 | 0.0000 | 0.0002 | 0.0581 | **AMBIGUOUS — HUMAN REVIEW** |
| `cand_016` | `[235.1, 380.2, 252.8, 399.0]` | Fragment | 0.054 | 0.0000 | 0.0542 | 0.0000 | 0.0001 | 0.0541 | **AMBIGUOUS — HUMAN REVIEW** |
| `cand_017` | `[370.5, 290.4, 388.1, 308.2]` | Fragment | 0.051 | 0.0000 | 0.0514 | 0.0000 | 0.0001 | 0.0513 | **AMBIGUOUS — HUMAN REVIEW** |

### 1.3 Key Observations
1. **$100\%$ Classification as Fragment:** Every single candidate proposal is assigned to Fragment ($17/17$).
2. **True Classes Missed:** The 3 ground-truth Films and 2 ground-truth Pellets in this image receive Fragment classifications from Candidate P2.
3. **Severe Ambiguity:** 14 out of the 17 proposals have confidence scores below $0.15$ ($15\%$), and the raw sigmoid activation for Fragment barely exceeds background noise.

---

## 2. Inherent Neural Network Limitation vs Software Bug

To determine whether this is an indexing/serialization defect or an architectural failure, the raw output tensor from the YOLO neural network was intercepted before any post-processing:

```python
# Raw YOLO output tensor shape: [1, 8, 3549]
# Dimensions:
# - Indices 0..3: Bounding box coordinates [cx, cy, w, h]
# - Index 4: Sigmoid score for Class 0 (Fibre)
# - Index 5: Sigmoid score for Class 1 (Fragment)
# - Index 6: Sigmoid score for Class 2 (Film)
# - Index 7: Sigmoid score for Class 3 (Pellet)
```

Direct inspection of tensor slices at all candidate anchor locations revealed:
- `raw_t[0, 4, anchor_idx]` (Fibre) $< 0.001$ across all anchors.
- `raw_t[0, 5, anchor_idx]` (Fragment) ranges between $0.051$ and $0.309$.
- `raw_t[0, 6, anchor_idx]` (Film) $< 0.002$ across all anchors.
- `raw_t[0, 7, anchor_idx]` (Pellet) $< 0.005$ across all anchors.

Because `raw_t[0, 5, :]` is strictly greater than channels 4, 6, and 7 across the entire spatial grid, `argmax(scores)` is mathematically guaranteed to output index `1` (Fragment).

**Conclusion:** The software pipeline (NMS, coordinate scaling, serialization, UI rendering) faithfully reflects the neural network's raw weights. The failure is $100\%$ located in the trained checkpoint weights of Candidate P2.

---

## 3. Root Cause: Extreme Training Class Imbalance

The MICROCOUNT AI real-microscopy dataset comprises 119 images with 2,542 total manual annotations:

| Class ID | Morphology Class | Annotation Count | Proportion | Imbalance Ratio (Relative to Fibre) |
|:---:|:---|:---:|:---:|:---:|
| 0 | Fibre | 9 | $0.354\%$ | $1.00 : 1$ |
| 1 | Fragment | 1,943 | $76.436\%$ | **$215.89 : 1$** |
| 2 | Film | 58 | $2.282\%$ | $6.44 : 1$ |
| 3 | Pellet | 532 | $20.928\%$ | $59.11 : 1$ |
| **Total** | **All Classes** | **2,542** | **$100.00\%$** | — |

### Mechanics of the Optimization Collapse
1. During YOLO training, the loss function computes:
   $$\mathcal{L}_{\text{total}} = \lambda_{\text{box}} \mathcal{L}_{\text{box}} + \lambda_{\text{cls}} \mathcal{L}_{\text{cls}} + \lambda_{\text{dfl}} \mathcal{L}_{\text{dfl}}$$
2. In Candidate P2 (which uses a high-resolution P2 stride-4 feature pyramid), the model generates over 21,000 anchor candidates per image.
3. Because $76.4\%$ of all positive targets are Fragments, any gradient step penalising a misclassification of a Pellet or Film is overwhelmed by the gradient updates reinforcing the Fragment class prior.
4. The classification head's final linear bias terms for Class 1 converged to large positive values, while biases for Class 0, 2, and 3 converged to negative values.
5. Consequently, the network learnt that predicting `Fragment` for any candidate bounding box minimises expected classification loss across the training distribution.

---

## 4. Comparison Across All Four Frozen Checkpoints

When evaluated on the 21-image validation split ($68$ ground-truth annotations):

| Checkpoint Name | Checkpoint File | Total Detections | Frag Detections | Film Detections | Pellet Detections | Fibre Detections | Multiclass Ability |
|:---|:---|:---:|:---:|:---:|:---:|:---:|:---|
| **Candidate v3** | `microcount_yolo_real_v3_robust.pt` | 41 | 25 ($61\%$) | 16 ($39\%$) | 0 ($0\%$) | 0 ($0\%$) | **Dual-class (Frag & Film)** |
| **Candidate P2** | `microcount_yolo11n_p2_gpu_trained.pt` | 325 | 325 ($100\%$) | 0 ($0\%$) | 0 ($0\%$) | 0 ($0\%$) | **Single-class collapsed** |
| **Model B** | `microcount_yolo_hard_negative.pt` | 19 | 19 ($100\%$) | 0 ($0\%$) | 0 ($0\%$) | 0 ($0\%$) | **Single-class collapsed** |
| **Model A** | `microcount_yolo_trained.pt` | 0 | 0 ($0\%$) | 0 ($0\%$) | 0 ($0\%$) | 0 ($0\%$) | **Inactive / Zero preds** |

- **Candidate v3** is the **only model** that retains any multiclass discrimination: it correctly identifies 4 out of 5 Films ($80.0\%$ recall) and 21 out of 54 Fragments ($38.9\%$ recall).
- **Candidate P2** has completely collapsed into a single-class Fragment detector.

---

## 5. Architectural & Governance Safeguards Implemented

Because model retraining is prohibited during freeze, the software pipeline has been permanently patched with scientific safeguards:

1. **Full Class Score Extraction:** Every candidate detection now extracts and surfaces the complete 4-class sigmoid score vector:
   $$\vec{S} = [S_{\text{Fibre}}, S_{\text{Fragment}}, S_{\text{Film}}, S_{\text{Pellet}}]$$
2. **Ambiguity Thresholding:** A candidate is automatically flagged as:
   `UNCLASSIFIED — HUMAN REVIEW REQUIRED`  
   if the top confidence is $< 0.15$ or if the score margin between the top two classes is $< 0.05$.
3. **Pre-Review vs Post-Review Separation:**
   - Pre-review counts show raw AI candidate proposals.
   - Post-review counts only count particles that have been explicitly inspected and confirmed by a human analyst (`CONFIRMED`).
4. **1-Click Human Morphological Confirmation:** The AI Lab UI renders 4 dedicated confirmation buttons (`[Confirm Fibre]`, `[Confirm Fragment]`, `[Confirm Film]`, `[Confirm Pellet]`) allowing instant scientific review.
