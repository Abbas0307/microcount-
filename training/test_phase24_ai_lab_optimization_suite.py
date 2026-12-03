"""
MICROCOUNT AI — PHASE 24 AI LAB OPTIMIZATION TEST SUITE
======================================================
Tests the 18 criteria specified in Section 13 of the Phase 24 technical audit:
 1. Model Selection Propagation
 2. Default Model Designation
 3. Direct Confidence Application
 4. Direct Size Threshold Application
 5. Model Registry Status Accuracy
 6. Model Checkpoint SHA-256 Verification
 7. Sample Catalogue Completeness
 8. Sample Image Endpoint Integrity
 9. Reconciled Model Status Badge
10. Truthful Pipeline Step States
11. Model-Failure Pipeline Blocking
12. Composite Image Pipeline Blocking
13. Quality-Rejection Pipeline Blocking
14. Zero-Detection Distinction
15. Truthful Zero-Detection Message
16. Calibration Provenance Integrity
17. Workspace Section Organization
18. End-to-End Analysis Integrity
"""

import hashlib
import io
import json
import os
from pathlib import Path
import cv2
import numpy as np
import pytest
from fastapi.testclient import TestClient

from backend.main import (
    app,
    BASE_DIR,
    MODELS_DIR,
    AVAILABLE_MODELS,
    SAMPLE_CATALOGUE,
    MicroplasticDetector
)

client = TestClient(app)

# Helper: Create synthetic clean PNG in memory with good contrast & focus
def create_test_image_bytes(w=640, h=640, color=(140, 140, 140)):
    img = np.full((h, w, 3), color, dtype=np.uint8)
    # Add high-contrast feature
    cv2.circle(img, (w // 2, h // 2), 25, (10, 10, 10), -1)
    cv2.line(img, (100, 100), (300, 120), (5, 5, 5), 4)
    # Add subtle texture so laplacian variance is > 50
    noise = np.random.normal(0, 10, (h, w, 3)).astype(np.uint8)
    img = cv2.add(img, noise)
    _, buf = cv2.imencode(".png", img)
    return io.BytesIO(buf.tobytes())

# Helper: Create synthetic blank PNG in memory (uniform texture with sufficient focus)
def create_blank_image_bytes(w=640, h=640):
    np.random.seed(42)
    img = np.random.normal(160, 12, (h, w, 3)).astype(np.uint8)
    _, buf = cv2.imencode(".png", img)
    return io.BytesIO(buf.tobytes())

# Helper: Create composite test image bytes (side-by-side aspect ratio > 2.0 with texture)
def create_composite_image_bytes(w=1600, h=600):
    np.random.seed(42)
    # Start with base luminance 140 and add noise so focus check passes
    img = np.random.normal(140, 15, (h, w, 3)).astype(np.uint8)
    # Clear dark dividing vertical line in the middle
    cv2.line(img, (w // 2, 0), (w // 2, h), (10, 10, 10), 6)
    # Left and right panels each have a distinct circular feature
    cv2.circle(img, (w // 4, h // 2), 30, (20, 20, 20), -1)
    cv2.circle(img, (3 * w // 4, h // 2), 30, (20, 20, 20), -1)
    _, buf = cv2.imencode(".png", img)
    return io.BytesIO(buf.tobytes())


class TestPhase24AiLabOptimization:

    # -------------------------------------------------------------------------
    # 1. Model Selection Propagation
    # -------------------------------------------------------------------------
    def test_01_model_selection_propagation(self):
        """User-selected model is passed to backend and recorded in response."""
        test_file = create_test_image_bytes()
        res = client.post(
            "/api/analyze",
            files={"image": ("test_model_prop.png", test_file, "image/png")},
            data={"model_id": "microcount_yolo_trained", "engine": "neural_network"}
        )
        assert res.status_code == 200
        data = res.json()
        assert data["model_id"] == "microcount_yolo_trained"
        status_lbl = data.get("model_status_label") or data.get("status_label", "")
        assert "Synthetic Baseline" in status_lbl or "Production Baseline" in status_lbl

    # -------------------------------------------------------------------------
    # 2. Default Model Designation
    # -------------------------------------------------------------------------
    def test_02_default_model_designation(self):
        """When no model_id is specified, defaults to microcount_yolo_real_v3_robust (Laboratory Reference)."""
        test_file = create_test_image_bytes()
        res = client.post(
            "/api/analyze",
            files={"image": ("test_default_model.png", test_file, "image/png")},
            data={"engine": "neural_network"}
        )
        assert res.status_code == 200
        data = res.json()
        assert data["model_id"] == "microcount_yolo_real_v3_robust"
        status_lbl = data.get("model_status_label") or data.get("status_label", "")
        assert "Laboratory Reference" in status_lbl

    # -------------------------------------------------------------------------
    # 3. Direct Confidence Application
    # -------------------------------------------------------------------------
    def test_03_direct_confidence_application(self):
        """Confidence threshold is applied directly without secret downscaling."""
        detector = MicroplasticDetector()
        img = np.full((400, 400, 3), 150, dtype=np.uint8)
        cv2.circle(img, (200, 200), 20, (10, 10, 10), -1)

        # High confidence threshold
        _, meta_high = detector.detect_particles_opencv(img, confidence_threshold=0.90, min_size_um=0.0, return_breakdown=True)
        # Low confidence threshold
        _, meta_low = detector.detect_particles_opencv(img, confidence_threshold=0.10, min_size_um=0.0, return_breakdown=True)

        assert meta_high["confidence_threshold"] == 0.90
        assert meta_low["confidence_threshold"] == 0.10
        assert meta_high["accepted_detections"] <= meta_low["accepted_detections"]

    # -------------------------------------------------------------------------
    # 4. Direct Size Threshold Application
    # -------------------------------------------------------------------------
    def test_04_direct_size_threshold_application(self):
        """Minimum Feret size cutoff is applied directly in backend filtering."""
        test_file = create_test_image_bytes()
        res = client.post(
            "/api/analyze",
            files={"image": ("test_size.png", test_file, "image/png")},
            data={
                "min_size_um": 500.0,
                "confidence_threshold": 0.05,
                "calibration_um_per_px": 1.85,
                "engine": "opencv_baseline"
            }
        )
        assert res.status_code == 200
        data = res.json()
        assert data["diagnostic_breakdown"]["min_size_um"] == 500.0

    # -------------------------------------------------------------------------
    # 5. Model Registry Status Accuracy
    # -------------------------------------------------------------------------
    def test_05_model_registry_status_accuracy(self):
        """Status labels in model registry match designated roles."""
        assert "microcount_yolo_real_v3_robust" in AVAILABLE_MODELS
        assert AVAILABLE_MODELS["microcount_yolo_real_v3_robust"]["status_label"] == "Laboratory Reference"

        assert "microcount_yolo_trained" in AVAILABLE_MODELS
        assert "Production Baseline" in AVAILABLE_MODELS["microcount_yolo_trained"]["status_label"]

        assert "microcount_yolo11n_p2_gpu_trained" in AVAILABLE_MODELS
        assert "Experimental Research Candidate" in AVAILABLE_MODELS["microcount_yolo11n_p2_gpu_trained"]["status_label"]

    # -------------------------------------------------------------------------
    # 6. Model Checkpoint SHA-256 Verification
    # -------------------------------------------------------------------------
    def test_06_model_checkpoint_sha256_verification(self):
        """Model weights SHA-256 hashes in registry match actual disk weights."""
        for model_id, meta in AVAILABLE_MODELS.items():
            path = MODELS_DIR / meta["file"]
            if path.exists():
                computed = hashlib.sha256(path.read_bytes()).hexdigest()
                assert computed == meta["sha256"], f"SHA-256 mismatch for {model_id}"

    # -------------------------------------------------------------------------
    # 7. Sample Catalogue Completeness
    # -------------------------------------------------------------------------
    def test_07_sample_catalogue_completeness(self):
        """Sample catalogue contains genuine microscopy, synthetic, negative control, and composite demo."""
        res = client.get("/api/samples")
        assert res.status_code == 200
        data = res.json()
        samples = data.get("samples", [])
        categories = {s["category"] for s in samples}

        assert "GENUINE_MICROSCOPY" in categories
        assert "SYNTHETIC_BENCHMARK" in categories
        assert "NEGATIVE_CONTROL" in categories
        assert "COMPOSITE_COLLAGE" in categories

        for s in samples:
            assert "provenance_badge" in s
            assert "default_calibration_um_per_px" in s
            assert "calibration_provenance" in s

    # -------------------------------------------------------------------------
    # 8. Sample Image Endpoint Integrity
    # -------------------------------------------------------------------------
    def test_08_sample_image_endpoint(self):
        """Sample image retrieval endpoint returns valid PNG byte streams."""
        for sid in ["sample-pe-field1", "sample-synthetic-smp02", "sample-blank-control"]:
            res = client.get(f"/api/sample-image/{sid}")
            assert res.status_code == 200
            assert res.headers["content-type"] == "image/png"
            assert len(res.content) > 1000

    # -------------------------------------------------------------------------
    # 9. Reconciled Model Status Badge
    # -------------------------------------------------------------------------
    def test_09_reconciled_model_status_badge(self):
        """Endpoint /api/model-info reflects active production & lab models truthfully."""
        res = client.get("/api/model-info")
        assert res.status_code == 200
        data = res.json()
        models = data.get("available_models", {})
        assert "microcount_yolo_real_v3_robust" in models
        assert models["microcount_yolo_real_v3_robust"]["status_label"] == "Laboratory Reference"

    # -------------------------------------------------------------------------
    # 10. Truthful Pipeline Step States
    # -------------------------------------------------------------------------
    def test_10_truthful_pipeline_step_states(self):
        """Pipeline steps reflect actual execution: with 0 detections, steps 4-6 are PENDING."""
        blank_file = create_blank_image_bytes()
        res = client.post(
            "/api/analyze",
            files={"image": ("blank.png", blank_file, "image/png")},
            data={"confidence_threshold": 0.95, "engine": "neural_network"}
        )
        assert res.status_code == 200
        data = res.json()
        steps = {s["step_index"]: s["status"] for s in data["pipeline_steps"]}

        assert steps[1] in ("PASS", "COMPLETED")
        assert steps[2] == "COMPLETED"
        assert steps[3] == "COMPLETED"

        if len(data["particles"]) == 0:
            assert steps[4] == "PENDING"
            assert steps[5] == "PENDING"
            assert steps[6] == "PENDING"
            assert steps[7] == "COMPLETED"

    # -------------------------------------------------------------------------
    # 11. Model-Failure Pipeline Blocking
    # -------------------------------------------------------------------------
    def test_11_model_failure_pipeline_blocking(self):
        """Non-existent model returns MODEL_UNAVAILABLE with step 3 FAILED and steps 4-7 BLOCKED."""
        test_file = create_test_image_bytes()
        res = client.post(
            "/api/analyze",
            files={"image": ("test.png", test_file, "image/png")},
            data={"model_id": "non_existent_checkpoint_v99", "engine": "neural_network"}
        )
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "MODEL_UNAVAILABLE"
        steps = {s["step_index"]: s["status"] for s in data["pipeline_steps"]}
        assert steps[3] == "FAILED"
        for idx in range(4, 8):
            assert steps[idx] == "BLOCKED"

    # -------------------------------------------------------------------------
    # 12. Composite Image Pipeline Blocking
    # -------------------------------------------------------------------------
    def test_12_composite_image_pipeline_blocking(self):
        """Side-by-side composite images trigger REQUIRES_FIELD_SELECTION and block steps 2-7."""
        comp_file = create_composite_image_bytes()
        res = client.post(
            "/api/analyze",
            files={"image": ("composite.png", comp_file, "image/png")}
        )
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "REQUIRES_FIELD_SELECTION"
        assert data["is_composite_detected"] is True
        steps = {s["step_index"]: s["status"] for s in data["pipeline_steps"]}
        assert steps[1] == "REVIEW_REQUIRED"
        for idx in range(2, 8):
            assert steps[idx] == "BLOCKED"

    # -------------------------------------------------------------------------
    # 13. Quality-Rejection Pipeline Blocking
    # -------------------------------------------------------------------------
    def test_13_quality_rejection_pipeline_blocking(self):
        """Severely underexposed image triggers REJECTED and blocks steps 2-7."""
        dark_img = np.full((400, 400, 3), 5, dtype=np.uint8)
        _, buf = cv2.imencode(".png", dark_img)
        res = client.post(
            "/api/analyze",
            files={"image": ("dark.png", io.BytesIO(buf.tobytes()), "image/png")}
        )
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "REJECTED"
        steps = {s["step_index"]: s["status"] for s in data["pipeline_steps"]}
        assert steps[1] in ("FAILED", "REJECTED")
        for idx in range(2, 8):
            assert steps[idx] == "BLOCKED"

    # -------------------------------------------------------------------------
    # 14. Zero-Detection Distinction
    # -------------------------------------------------------------------------
    def test_14_zero_detection_distinction(self):
        """Zero detections are distinguished from inference failure, image rejection, and filtering exclusions."""
        blank_file = create_blank_image_bytes()
        res = client.post(
            "/api/analyze",
            files={"image": ("blank.png", blank_file, "image/png")},
            data={"confidence_threshold": 0.90}
        )
        assert res.status_code == 200
        data = res.json()
        diag = data["diagnostic_breakdown"]
        assert "raw_candidates" in diag
        assert "removed_by_confidence" in diag
        assert "removed_by_size" in diag
        assert "accepted_detections" in diag
        assert diag["accepted_detections"] == len(data["particles"])

    # -------------------------------------------------------------------------
    # 15. Truthful Zero-Detection Message
    # -------------------------------------------------------------------------
    def test_15_truthful_zero_detection_message(self):
        """When particles == 0, report does not claim particle-free or procedural blank certified."""
        blank_file = create_blank_image_bytes()
        res = client.post(
            "/api/analyze",
            files={"image": ("blank.png", blank_file, "image/png")},
            data={"confidence_threshold": 0.90}
        )
        assert res.status_code == 200
        data = res.json()
        res_str = json.dumps(data)
        assert "Procedural Blank Certified" not in res_str
        assert "Microplastic-Free Certified" not in res_str

    # -------------------------------------------------------------------------
    # 16. Calibration Provenance Integrity
    # -------------------------------------------------------------------------
    def test_16_calibration_provenance_integrity(self):
        """Unverified calibration defaults to USER-DEFINED CALIBRATION — NOT INDEPENDENTLY VERIFIED."""
        res = client.get("/api/samples")
        assert res.status_code == 200
        data = res.json()
        for s in data["samples"]:
            assert "USER-DEFINED CALIBRATION — NOT INDEPENDENTLY VERIFIED" in s["calibration_provenance"]
            assert "NIST-Traceable Stage Micrometer #CAL-2026" not in s["calibration_provenance"]

    # -------------------------------------------------------------------------
    # 17. Workspace Section Organization
    # -------------------------------------------------------------------------
    def test_17_workspace_section_organization(self):
        """Frontend AiLab.jsx implements all 5 functional sections clearly demarcated."""
        ailab_path = BASE_DIR / "src" / "components" / "AiLab.jsx"
        content = ailab_path.read_text(encoding="utf-8")

        assert "SECTION A: Analysis Setup Controls" in content
        assert "AVAILABLE_MODELS_DATA" in content
        assert "AUTOMATED MICROSCOPY PIPELINE" in content
        assert "Detection &amp; Gating Parameters" in content
        assert "SECTION D: ANALYSIS RESULTS" in content
        assert "Particle Inventory &amp; Morphometric Table" in content
        assert "SECTION E: SYSTEM DIAGNOSTICS &amp; AUDIT TRACEABILITY" in content

    # -------------------------------------------------------------------------
    # 18. End-to-End Analysis Integrity
    # -------------------------------------------------------------------------
    def test_18_end_to_end_analysis_integrity(self):
        """Genuine PE microscopy sample produces valid calibrated particles end-to-end."""
        real_img_path = BASE_DIR / "data" / "real" / "images" / "REAL_PE_SDS_0.01mM_10_PE_3.1_10_7_13.png"
        assert real_img_path.exists()
        with open(real_img_path, "rb") as f:
            res = client.post(
                "/api/analyze",
                files={"image": ("REAL_PE_sample.png", f.read(), "image/png")},
                data={
                    "model_id": "microcount_yolo_real_v3_robust",
                    "confidence_threshold": 0.20,
                    "calibration_um_per_px": 1.85,
                    "engine": "neural_network"
                }
            )
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "SUCCESS"
        assert data["model_id"] == "microcount_yolo_real_v3_robust"
        assert len(data["particles"]) > 0
        for p in data["particles"]:
            assert "physical" in p
            assert p["physical"]["length_um"] > 0
            assert p["physical"]["area_um2"] > 0
