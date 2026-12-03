"""
MICROCOUNT AI — Phase 22 Final Release Completion & Verification Suite
Validates:
1. System health endpoints (/health, /api/health)
2. Model registry & governance metadata integrity
3. Multi-model inference dispatch (v3 Reference, P2 Research, Model B, Production Baseline, OpenCV Baseline)
4. Scientific measurement integrity safeguards (calibrated µm vs uncalibrated px, no mass/volumetric fabrication)
5. Image quality assessment (contrast, focus, crowding, background interference, review recommendations)
6. Robust error handling (empty files, corrupted buffers, missing data)
7. Scientific reporting pipeline (CSV export with uncalibrated/calibrated schemas, HTML audit certificate with FTIR notice)
8. Biologist review queue and ground-truth feedback integration
"""

import os
import sys
import json
import base64
import unittest
import numpy as np
import cv2
from pathlib import Path
from fastapi.testclient import TestClient

# Ensure root directory is on path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
sys.path.insert(0, str(BASE_DIR / "backend"))

from backend.main import app, AVAILABLE_MODELS, MicroplasticDetector
from backend.measurement import MorphometricAnalyzer
from backend.preprocessor import ImageQualityValidator

client = TestClient(app)

class TestPhase22ReleaseCompletionSuite(unittest.TestCase):

    def setUp(self):
        # Create a synthetic 416x416 test image simulating brightfield microscopy with a particle
        self.img = np.ones((416, 416, 3), dtype=np.uint8) * 140
        # Draw a synthetic fiber
        cv2.line(self.img, (100, 100), (300, 120), (40, 40, 40), 5)
        # Draw a synthetic fragment
        cv2.circle(self.img, (220, 260), 25, (30, 30, 30), -1)
        _, self.img_encoded = cv2.imencode(".png", self.img)
        self.img_bytes = self.img_encoded.tobytes()

    def test_01_health_endpoints(self):
        """Confirm /health and /api/health return HTTP 200 with complete service status."""
        for path in ["/health", "/api/health"]:
            res = client.get(path)
            self.assertEqual(res.status_code, 200)
            data = res.json()
            self.assertEqual(data["status"], "healthy")
            self.assertIn("MicroCount AI", data["service"])
            self.assertIn("models_available", data)
            self.assertIn("microcount_yolo_trained", data["models_available"])
            self.assertIn("microcount_yolo_real_v3_robust", data["models_available"])
            self.assertIn("microcount_yolo11n_p2_gpu_trained", data["models_available"])

    def test_02_model_registry_governance(self):
        """Confirm model-info endpoint returns registry with strict governance roles."""
        res = client.get("/api/model-info")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data.get("active_model"), "microcount_yolo_trained")
        models = data.get("models", {})
        self.assertIn("microcount_yolo11n_p2_gpu_trained", models)
        p2_status = models["microcount_yolo11n_p2_gpu_trained"]["status"]
        self.assertIn("NOT Promoted to Production", p2_status)

    def test_03_multi_model_inference_dispatch(self):
        """Confirm inference correctly identifies each model without silent substitution."""
        for model_id in ["microcount_yolo_trained", "microcount_yolo_real_v3_robust", "microcount_yolo11n_p2_gpu_trained"]:
            res = client.post(
                "/api/analyze",
                data={
                    "calibration_um_per_px": 1.85,
                    "confidence_threshold": 0.05,
                    "engine": "neural_network",
                    "model_id": model_id
                },
                files={"image": ("test.png", self.img_bytes, "image/png")}
            )
            self.assertEqual(res.status_code, 200)
            result = res.json()
            self.assertEqual(result["status"], "SUCCESS")
            self.assertEqual(result["model_id"], model_id)
            self.assertIn("model_governance_role", result)
            self.assertIn("scientific_disclaimer", result)
            self.assertIn("FTIR", result["scientific_disclaimer"])

    def test_04_opencv_baseline_inference(self):
        """Confirm OpenCV baseline executes independently without deep learning."""
        res = client.post(
            "/api/analyze",
            data={
                "calibration_um_per_px": 1.85,
                "confidence_threshold": 0.25,
                "engine": "opencv_baseline"
            },
            files={"image": ("test.png", self.img_bytes, "image/png")}
        )
        self.assertEqual(res.status_code, 200)
        result = res.json()
        self.assertEqual(result["status"], "SUCCESS")
        self.assertEqual(result["is_deep_learning"], False)
        self.assertIn("OpenCV Morphometric Baseline", result["engine_used"])
        self.assertGreater(len(result["particles"]), 0)

    def test_05_scientific_measurement_safeguards_uncalibrated(self):
        """Confirm uncalibrated inputs strictly output pixel units and suppress physical mass."""
        res = client.post(
            "/api/analyze",
            data={
                "calibration_um_per_px": -1.0, # Uncalibrated flag
                "confidence_threshold": 0.25,
                "engine": "opencv_baseline"
            },
            files={"image": ("test.png", self.img_bytes, "image/png")}
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        stats = data["statistics"]
        self.assertEqual(stats["is_calibrated"], False)
        self.assertEqual(stats["measurement_units"], "px")
        self.assertIsNone(stats["mean_length_um"])
        self.assertIsNone(stats["total_estimated_mass_ug"])
        self.assertIsNone(stats["particles_per_litre"])
        self.assertIn("Unavailable", stats["particles_per_litre_status"])

        # Check per-particle metrics
        for p in data["particles"]:
            self.assertEqual(p["is_calibrated"], False)
            self.assertEqual(p["units"], "px")
            self.assertIsNone(p["physical"]["length_um"])
            self.assertIsNone(p["physical"]["estimated_mass_ug"])
            self.assertGreater(p["pixels"]["feret_length_px"], 0)

    def test_06_scientific_measurement_safeguards_calibrated(self):
        """Confirm calibrated inputs correctly output microns and physical mass."""
        res = client.post(
            "/api/analyze",
            data={
                "calibration_um_per_px": 1.85,
                "confidence_threshold": 0.25,
                "engine": "opencv_baseline"
            },
            files={"image": ("test.png", self.img_bytes, "image/png")}
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        stats = data["statistics"]
        self.assertEqual(stats["is_calibrated"], True)
        self.assertEqual(stats["measurement_units"], "µm")
        self.assertIsNotNone(stats["mean_length_um"])
        self.assertIsNotNone(stats["total_estimated_mass_ug"])
        self.assertIsNone(stats["particles_per_litre"]) # Volumetric concentration never fabricated without L
        for p in data["particles"]:
            self.assertEqual(p["is_calibrated"], True)
            self.assertEqual(p["units"], "µm")
            self.assertIsNotNone(p["physical"]["length_um"])

    def test_07_image_quality_assessment(self):
        """Confirm ImageQualityValidator computes contrast, focus, crowding, and review flags."""
        is_valid, status, reason, metrics, preprocessed = ImageQualityValidator.validate_and_preprocess(self.img)
        self.assertTrue(is_valid)
        self.assertIn("contrast_score", metrics)
        self.assertIn("laplacian_variance", metrics)
        self.assertIn("crowding_density_percentage", metrics)
        self.assertIn("quality_assessment", metrics)
        self.assertIn("human_review_recommended", metrics)

    def test_08_error_handling_empty_and_corrupt(self):
        """Confirm empty and corrupted uploads are gracefully rejected with HTTP 400."""
        # Empty file
        res_empty = client.post(
            "/api/analyze",
            files={"image": ("empty.png", b"", "image/png")}
        )
        self.assertEqual(res_empty.status_code, 400)

        # Corrupted bytes
        res_corrupt = client.post(
            "/api/analyze",
            files={"image": ("corrupt.png", b"NOT_A_VALID_IMAGE_DATA_STREAM", "image/png")}
        )
        self.assertEqual(res_corrupt.status_code, 400)

    def test_09_csv_and_html_report_generation(self):
        """Confirm CSV and HTML reports generate with full scientific metadata and FTIR disclaimers."""
        # Run analysis first to populate cache
        res_an = client.post(
            "/api/analyze",
            data={
                "calibration_um_per_px": 1.85,
                "confidence_threshold": 0.25,
                "engine": "opencv_baseline"
            },
            files={"image": ("test.png", self.img_bytes, "image/png")}
        )
        self.assertEqual(res_an.status_code, 200)
        aid = res_an.json()["analysis_id"]

        # CSV Report
        res_csv = client.post("/api/report", json={"analysis_id": aid, "format": "csv"})
        self.assertEqual(res_csv.status_code, 200)
        self.assertIn("text/csv", res_csv.headers["content-type"])
        csv_text = res_csv.text
        self.assertIn("Particle_ID,Class,Confidence", csv_text)
        self.assertIn("FTIR", csv_text)

        # HTML Report
        res_html = client.post("/api/report", json={"analysis_id": aid, "format": "html"})
        self.assertEqual(res_html.status_code, 200)
        self.assertIn("text/html", res_html.headers["content-type"])
        html_text = res_html.text
        self.assertIn("MICROCOUNT AI // ENVIRONMENTAL LABORATORY AUDIT REPORT", html_text)
        self.assertIn("FTIR", html_text)
        self.assertIn("Raman spectroscopy", html_text)
        self.assertIn("SEE THE INVISIBLE. MEASURE THE IMPACT.", html_text)

    def test_10_history_and_feedback_queue(self):
        """Confirm analysis history and human review queue record and retrieve items."""
        res_hist = client.get("/api/history")
        self.assertEqual(res_hist.status_code, 200)
        hist_data = res_hist.json()
        self.assertIn("history", hist_data)
        self.assertGreater(hist_data["count"], 0)

        # Feedback logging
        feedback_payload = {
            "analysis_id": "test_aid_001",
            "particle_id": "cv_001",
            "action": "confirmed",
            "original_class": "Fibre",
            "verified_class": "Fibre",
            "notes": "Verified under 40x stereomicroscope"
        }
        res_fb = client.post("/api/feedback", json=feedback_payload)
        self.assertEqual(res_fb.status_code, 200)
        self.assertEqual(res_fb.json()["status"], "SUCCESS")

    def test_11_composite_image_detection_and_blocking(self):
        """Confirm multi-panel composite images trigger REQUIRES_FIELD_SELECTION and block steps 2-7."""
        # Create 2172x724 composite image with membrane texture simulating side-by-side microscopy
        np.random.seed(42)
        noise = np.random.normal(130, 20, (724, 2172)).astype(np.uint8)
        comp_img = cv2.cvtColor(noise, cv2.COLOR_GRAY2BGR)
        cv2.line(comp_img, (1086, 0), (1086, 724), (20, 20, 20), 4)  # Central dividing seam

        _, enc = cv2.imencode(".png", comp_img)
        res = client.post(
            "/api/analyze",
            data={"calibration_um_per_px": 1.85, "confidence_threshold": 0.25, "engine": "opencv_baseline"},
            files={"image": ("composite_field_2172x724.png", enc.tobytes(), "image/png")}
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["status"], "REQUIRES_FIELD_SELECTION")
        self.assertTrue(data["is_composite_detected"])
        self.assertTrue(data.get("requires_field_selection"))
        self.assertEqual(len(data["particles"]), 0)

        # Verify pipeline execution states: Step 1 = REVIEW_REQUIRED, Steps 2-7 = BLOCKED
        steps = data["pipeline_steps"]
        self.assertEqual(len(steps), 7)
        self.assertEqual(steps[0]["status"], "REVIEW_REQUIRED")
        for s in steps[1:]:
            self.assertEqual(s["status"], "BLOCKED")

    def test_12_composite_image_report_withheld(self):
        """Confirm scientific report generation is withheld (HTTP 400) on unresolved composite images."""
        np.random.seed(42)
        noise = np.random.normal(130, 20, (724, 2172)).astype(np.uint8)
        comp_img = cv2.cvtColor(noise, cv2.COLOR_GRAY2BGR)
        cv2.line(comp_img, (1086, 0), (1086, 724), (20, 20, 20), 4)

        _, enc = cv2.imencode(".png", comp_img)
        res = client.post(
            "/api/analyze",
            data={"calibration_um_per_px": 1.85, "confidence_threshold": 0.25, "engine": "opencv_baseline"},
            files={"image": ("composite.png", enc.tobytes(), "image/png")}
        )
        self.assertEqual(res.status_code, 200)
        aid = res.json()["analysis_id"]

        # Attempt to export report
        res_rep = client.post("/api/report", json={"analysis_id": aid, "format": "html"})
        self.assertEqual(res_rep.status_code, 400)
        self.assertIn("withheld for unresolved composite images", res_rep.json()["detail"])

    def test_13_uncalibrated_upload_safeguards(self):
        """Confirm uncalibrated uploads (-1.0) do not fabricate physical masses or metrics."""
        res = client.post(
            "/api/analyze",
            data={"calibration_um_per_px": -1.0, "confidence_threshold": 0.25, "engine": "opencv_baseline"},
            files={"image": ("uncalibrated.png", self.img_bytes, "image/png")}
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["status"], "SUCCESS")
        for p in data["particles"]:
            phys = p.get("physical", {})
            self.assertIsNone(phys.get("estimated_mass_ug"))
            self.assertIsNone(phys.get("length_um"))
            self.assertIn("Uncalibrated", phys.get("size_bracket_label", ""))

if __name__ == "__main__":
    unittest.main()
