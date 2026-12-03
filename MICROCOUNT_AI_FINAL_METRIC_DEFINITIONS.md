# MICROCOUNT AI — FINAL METRIC DEFINITIONS & MATCHING PROTOCOL

**Date:** November 9, 2026  
**Document Purpose:** Mathematical specification of evaluation metrics, matching protocols, and statistical accounting rules.

---

## 1. SPATIAL MATCHING VS MORPHOLOGY CLASSIFICATION

MicroCount AI strictly separates **spatial localization** from **morphological classification**:

```
[Candidate Proposal] ----> [Step 1: Spatial Matching (IoU >= 0.25)]
                                      |
                      +---------------+---------------+
                      |                               |
                   Matched                        Unmatched
                      |                               |
         [Step 2: Class Agreement?]             [False Positive]
              /              \
            Yes               No
             |                 |
      [True Positive]   [Classification Error:
                         FN for True Class,
                         FP for Pred Class]
```

### Mathematical Formulation:
1. **Spatial IoU Matrix:**
   Given $M$ ground truth particles $G = \{g_1, \dots, g_M\}$ and $N$ predicted candidates $P = \{p_1, \dots, p_N\}$, the bounding-box intersection-over-union matrix $S \in \mathbb{R}^{M \times N}$ is:
   $$S_{ij} = \frac{\text{Area}(B(g_i) \cap B(p_j))}{\text{Area}(B(g_i) \cup B(p_j))}$$

2. **Maximum Bipartite Matching:**
   A greedy bipartite assignment pairs predictions to ground-truth objects in descending order of spatial IoU, subject to $S_{ij} \ge \tau_{\text{IoU}} = 0.25$. Each ground truth object is paired with at most one prediction.

3. **Classification Evaluation:**
   For each spatially matched pair $(g_i, p_j)$:
   * If $\text{class}(g_i) == \text{class}(p_j)$: Count as **True Positive (TP)** for that class.
   * If $\text{class}(g_i) \ne \text{class}(p_j)$: Count as **False Negative (FN)** for $\text{class}(g_i)$, and **False Positive (FP)** for $\text{class}(p_j)$.

4. **Duplicate Handling:**
   Any additional prediction $p_k$ that overlaps an already matched ground truth object $g_i$ ($S_{ik} \ge \tau_{\text{IoU}}$) is counted as a **False Positive (FP)** for duplicate detection.

5. **Unmatched Objects:**
   * Any unpaired ground truth object $g_i$ counts as a **False Negative (FN)** for its class.
   * Any unpaired prediction $p_j$ (above operating threshold $\tau = 0.05$, excluding gated pores) counts as a **False Positive (FP)** for its class.

---

## 2. METRIC FORMULAS

* **Precision (per class $c$):**
  $$\text{Precision}_c = \frac{\text{TP}_c}{\text{TP}_c + \text{FP}_c}$$

* **Recall (per class $c$):**
  $$\text{Recall}_c = \frac{\text{TP}_c}{\text{TP}_c + \text{FN}_c}$$

* **F1-Score (per class $c$):**
  $$\text{F1}_c = \frac{2 \cdot \text{Precision}_c \cdot \text{Recall}_c}{\text{Precision}_c + \text{Recall}_c}$$

* **Macro F1:**
  $$\text{Macro F1} = \frac{1}{|C|} \sum_{c \in C} \text{F1}_c$$

* **Count Mean Absolute Error (MAE):**
  $$\text{MAE} = \frac{1}{|C|} \sum_{c \in C} |\text{Count}_{\text{pred}, c} - \text{Count}_{\text{gt}, c}|$$

* **False Positives per Megapixel (FP/MP):**
  $$\text{FP/MP}_c = \frac{\sum_{k=1}^K \text{FP}_{c, k}}{\frac{1}{10^6} \sum_{k=1}^K (W_k \times H_k)}$$
  where $K$ is the number of negative control images, and $W_k, H_k$ are image dimensions in pixels.
