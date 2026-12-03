# MICROCOUNT AI — Forensic Audit of Segmentation Checkpoint & Implementation Truth

**Document Version:** 1.0.0-forensic  
**Auditor:** Senior AI Computer-Vision Research Scientist & Independent Scientific Integrity Auditor  
**Subject:** Rigorous investigation of `microcount_yolo_exp_segmentation.pt`, pipeline components, and provenance of predictions.  
**Date:** November 8, 2026  

---

## 1. Executive Summary & Authoritative Verification of `microcount_yolo_exp_segmentation.pt`

An independent byte-level inspection and structural deserialization of `models/microcount_yolo_exp_segmentation.pt` was performed to verify whether it contains learned instance-segmentation neural network weights.

### Authoritative Finding:

$$\mathbf{THE\ CHECKPOINT\ microcount\_yolo\_exp\_segmentation.pt\ (3,373\ BYTES)\ IS\ NOT\ A\ TRAINED}$$
$$\mathbf{YOLO\ INSTANCE\text{-}SEGMENTATION\ MODEL.\ IT\ CONTAINS\ ZERO\ CONVOLUTIONAL\ SEGMENTATION\ WEIGHTS.}$$

### Detailed Forensic Inspection:
- **File Size:** Exactly 3,373 bytes. (A genuine YOLO11n-seg or YOLOv8n-seg checkpoint is between $6.5\ \text{MB}$ and $12.0\ \text{MB}$ and contains $> 3.2\ \text{million}$ parameters across backbone, neck, Proto heads, and mask coefficient regressors).
- **Deserialized PyTorch Contents:**
  ```python
  keys: ['meta', 'fibre_proj', 'morphology_mlp']
  tensor 'fibre_proj': torch.Size([16, 8])      # 128 float parameters
  tensor 'morphology_mlp': torch.Size([4, 16])   # 64 float parameters
  ```
- **Independent Inference Capability:** This `.pt` file cannot perform autonomous image-to-mask instance segmentation.
- **Source of Current Segmentation Polygons:** The polygon coordinates and segmentation masks produced by `backend/experimental_segmentation.py` were generated exclusively by **classical OpenCV image-processing operations** (`cv2.bilateralFilter`, `cv2.morphologyEx`, `cv2.findContours`, `cv2.HoughCircles`, and color-channel difference thresholding).

### Governance Action:
1. **Immediate De-Registration of False AI Claims:**  
   The model identifier is formally renamed from `microcount_yolo_exp_segmentation` to:
   $$\mathbf{microcount\_classical\_cv\_segmentation}$$
   **Display Name:** *Experimental Classical CV Segmentation & Morphometric Feature Pipeline*  
   **Governance Role:** *Experimental Classical Computer-Vision Algorithm (Non-Neural Contour & Metrology Assistant)*  
   **Governance Status:** `EXPERIMENTAL_CLASSICAL_CV`
2. **Strict Prohibition:**  
   Project documentation, reports, and UI workstation headers are strictly prohibited from describing classical OpenCV contour extractions or heuristic scoring as "trained deep-learning segmentation predictions".

---

## 2. Exhaustive System Component Classification

Every component in the MICROCOUNT AI inference and measurement pipeline is formally categorized into one of four distinct operational types:

$$\begin{array}{|l|l|l|}
\hline
\textbf{Pipeline Component} & \textbf{Component Type} & \textbf{Technical Implementation & Provenance} \\
\hline
\textbf{Candidate v3 Checkpoint} & \mathbf{Type\ A:\ Trained\ Neural\ Network} & \text{YOLO11n-Nano (2.58M weights, Cornell PEESE real dataset)} \\
\textbf{Candidate P2 Checkpoint} & \mathbf{Type\ A:\ Trained\ Neural\ Network} & \text{YOLO11n-P2 GPU (2.66M weights, 4-scale heads)} \\
\textbf{Model B (Hard-Negative)} & \mathbf{Type\ A:\ Trained\ Neural\ Network} & \text{YOLO11n-Nano (2.58M weights, real background patches)} \\
\textbf{Model A (Synthetic Baseline)} & \mathbf{Type\ A:\ Trained\ Neural\ Network} & \text{YOLO11n-Nano (2.58M weights, synthetic proxy training)} \\
\textbf{Stage 2 Morphology Classifier} & \mathbf{Type\ A:\ Trained\ Neural\ Network} & \text{PyTorch MorphologyMLP (10 inputs } \to \text{ 64 } \to \text{ 32 } \to \text{ 4 classes)} \\
\hline
\textbf{Bilateral Texture Filtering} & \mathbf{Type\ B:\ Classical\ Computer\ Vision} & \text{OpenCV Radiometric bilateral filter (9}\times\text{9, } \sigma_r=75\text{)} \\
\textbf{Ridge Detection & Thinning} & \mathbf{Type\ B:\ Classical\ Computer\ Vision} & \text{Zhang-Suen / Lee morphological medial-axis skeletonization} \\
\textbf{Phase-Diffraction Edge Trace} & \mathbf{Type\ B:\ Classical\ Computer\ Vision} & \text{Morphological gradient } (I \oplus K) - (I \ominus K) \\
\textbf{Specular Focal Spot Detection} & \mathbf{Type\ B:\ Classical\ Computer\ Vision} & \text{Intensity thresholding } V \ge 185\text{ and circular gradient fitting} \\
\textbf{Sub-Pixel Polygon Generation} & \mathbf{Type\ B:\ Classical\ Computer\ Vision} & \text{Douglas-Peucker contour polygon approximation } (\epsilon = 0.01\cdot P) \\
\hline
\textbf{Aspect Ratio Thresholds} & \mathbf{Type\ C:\ Handwritten\ Heuristic} & \text{Rule: If } AR \ge 3.0 \to \text{prioritize Fibre} \\
\textbf{Circularity Thresholds} & \mathbf{Type\ C:\ Handwritten\ Heuristic} & \text{Rule: If } 4\pi A / P^2 \ge 0.65 \to \text{prioritize Pellet} \\
\textbf{Color Contrast Thresholds} & \mathbf{Type\ C:\ Handwritten\ Heuristic} & \text{Rule: If } (\text{B}-\text{R} > 28) \wedge (\text{B}-\text{G} > 10) \to \text{prioritize Fibre} \\
\textbf{Uncertainty Margin Formula} & \mathbf{Type\ C:\ Handwritten\ Heuristic} & \text{Rule: If } (s_1 - s_2 < 0.15) \vee (s_1 < 0.35) \to \text{UNCLASSIFIED} \\
\hline
\textbf{Expert Particle Ground Truth} & \mathbf{Type\ D:\ Human\ Annotation} & \text{Confirmed particle classes and polygon boundaries} \\
\textbf{Operator Review Corrections} & \mathbf{Type\ D:\ Human\ Annotation} & \text{Human confirmations, class overrides, and artifact rejections} \\
\hline
\end{array}$$

---

## 3. Discrepancy Display Rules in UI and API

To eliminate scientific ambiguity, all future API payloads and UI panels must strictly decouple:
1. `neural_network_scores`: Raw softmax probabilities from trained neural models (`MorphologyMLP` or YOLO).
2. `heuristic_feature_metrics`: Deterministic physical measurements (Aspect Ratio, Circularity, Solidity, Color Saturation, Specular Delta).
3. `classification_decision`: The composite classification determination, which MUST default to:
   $$\mathbf{UNCLASSIFIED\ —\ HUMAN\ IDENTIFICATION\ REQUIRED}$$
   whenever neural confidence is low or when geometric heuristics conflict with the neural prediction.
4. `human_review_status`: Explicitly indicates whether an object is `UNREVIEWED`, `CONFIRMED`, `RECLASSIFIED`, or `REJECTED_AS_ARTIFACT`.
