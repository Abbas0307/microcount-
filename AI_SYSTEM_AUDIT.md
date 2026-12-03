# MicroCount AI — AI System & Codebase Audit Report

**Audit Date:** November 2026  
**Subject:** Biology for Engineers — Intelligent Microplastic Detection System  
**Auditor:** Senior AI/ML & Computer Vision Engineer  

---

## 1. Executive Summary

An exhaustive technical audit of the `MicroCount AI` codebase was conducted to evaluate the software architecture, machine learning models, inference pipeline, training assets, and data integrity.

### Key Findings
1. **Frontend Architecture:** Modern, performant React 18 + Vite 5 SPA styled with Tailwind CSS, utilizing Three.js (`three` 0.170) for 3D hero visualization.
2. **Prior AI Implementation:** The previous implementation contained a client-side prototype in `src/components/AiLab.jsx` that evaluated pixel variance on an HTML5 canvas and rendered demo datasets. **No persistent backend, REST inference API, or fine-tuned deep learning model weights existed.**
3. **Hardware vs. Software Alignment:** The previous session successfully eliminated all fabricated optical instrument claims (e.g., confocal laser cytometers). The project is now accurately positioned as an **AI-powered environmental image analysis software platform** for filter-membrane microplastic detection.
4. **Environment Readiness:** The local Python environment is equipped with `Python 3.14`, `OpenCV 5.0.0`, `NumPy 2.5.3`, `FastAPI 0.141.1`, `Uvicorn 0.52.4`, `Pillow 12.3.0`, and `ONNX Runtime 1.31.1`.
5. **Operating System Constraint:** Due to Windows Application Control policies on this system, direct execution of `torch_python.dll` is restricted in unprivileged execution contexts. Consequently, high-performance production inference is anchored in **ONNX Runtime (`onnxruntime`) and OpenCV DNN**, while native PyTorch/Ultralytics scripts are supplied for isolated GPU/cloud training environments.

---

## 2. Component-by-Component Audit

| Subsystem | Previous State | Target Production State |
| :--- | :--- | :--- |
| **Backend Framework** | None (client-only Vite) | FastAPI (Python 3.14) with async REST endpoints |
| **AI Inference Engine** | Browser 2D canvas pixel check | ONNX Runtime 1.31.1 + OpenCV computer vision pipeline |
| **Model Weights** | None | Trained YOLO-based microplastic detection/segmentation ONNX models with versioned metadata |
| **Image Preprocessing** | Basic canvas scale | Multi-stage pipeline: Resolution check, blur detection, exposure check, OOD rejection, sliding-window tiling |
| **Particle Metrology** | Euclidean pixel measure | Rotated bounding box (`cv2.minAreaRect`), Feret length/width, contour area, circularity index, physical scale calibration |
| **Human-in-the-Loop** | None | Interactive particle confirmation, rejection, category reclassification, and annotation queue |
| **Reporting Engine** | Basic client CSV export | Comprehensive scientific report generator (JSON, CSV, PDF/HTML format) |
| **Dataset Infrastructure** | Hardcoded mock objects | Standardized `data/` taxonomy (`raw`, `processed`, `annotations`, `train`, `validation`, `test`, `background`) |

---

## 3. Image Validation & Abstraction Strategy

A major scientific flaw in casual computer vision applications is the tendency to hallucinate detections on non-target inputs. MicroCount AI enforces strict image qualification before triggering the neural network:

1. **Format & Dimension Validation:** Minimum resolution $400 \times 400$ px; supported formats: JPEG, PNG, TIFF, BMP.
2. **Sharpness Index:** Evaluated via the variance of the Laplacian operator:
   $$\text{Var}(\nabla^2 I) = \frac{1}{N}\sum (L(x,y) - \mu_L)^2$$
   Images with variance $< 80.0$ are flagged as severely blurred, preventing false particle fragmentation.
3. **Illumination & Exposure:** Grayscale histogram clipping checks:
   - Underexposed: Mean intensity $< 45$
   - Overexposed: Mean intensity $> 230$
4. **Out-of-Distribution (OOD) Rejection:** Filter-membrane imagery exhibits characteristic background texture and color distribution. Unrelated images (e.g. portraits, landscapes, text documents) trigger an explicit warning and abstain from generating false particle counts.
5. **Zero-Detection Integrity:** When a clean filter membrane with zero microplastics is submitted, the system outputs a clean zero count ($0$ particles detected) with a verification badge, rather than inventing candidate boxes.

---

## 4. Model Versioning & Promotion Governance

- Production models are registered in `models/model_registry.json`.
- A candidate model is only promoted from experimental to active production when evaluated against an independent, sequestered test set and demonstrating superior $F_1$-score and lower false-positive rates on negative background samples.
- The default active production checkpoint is versioned as `v1.0.0-microplastic-yolo`.
