"""
MICROCOUNT AI — Phase 23 Academic Demonstration & Edge-Case Verification Suite
Covers:
- Task 2: Real End-to-End Workflow Verification (11 steps)
- Task 3: Negative and Edge-Case Robustness Testing (11 edge cases)
"""

import os
import sys
import io
import json
import time
import unittest
import numpy as np
import cv2
from pathlib import Path
from fastapi.testclient import TestClient

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
sys.path.insert(0, str(BASE_DIR / "backend"))

from backend.main import app, AVAILABLE_MODELS, MicroplasticDetector
from backend.measurement import MorphometricAnalyzer
from backend.preprocessor import ImageQualityValidator

client = TestClient(app)

class TestPhase23DemonstrationAndEdgeCases(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        # Locate genuine single-field microscopy image
        cls.real_image_path = BASE_DIR / "data" / "real" / "images" / "REAL_PE_SDS_0.01mM_10_PE_3.1_10_7_13.png"
        if not cls.real_image_path.exists():
            # Fallback to validation image
            cls.real_image_path = BASE_DIR / "data" / "validation" / "images" / "SMP_0006.png"
        cls.real_bytes = cls.real_image_path.read_bytes()

    # =========================================================================
    # TASK 2: REAL END-TO-END DEMONSTRATION WORKFLOW
    # =========================================================================

    def test_task2_01_application_launch_and_health(self):
        """Task 2.1: Verify application launch and health check endpoints."""
        res = client.get("/health")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["status"], "healthy")
        self.assertTrue(data["onnx_runtime_active"])
        self.assertIn("microcount_yolo_trained", data["models_available"])

    def test_task2_02_to_08_end_to_end_analysis_workflow(self):
        """Task 2.2-2.8: Test upload, decode, quality assessment, AI inference, overlays, classification, measurement."""
        res = client.post(
            "/api/analyze",
            data={
                "calibration_um_per_px": 1.85,
                "confidence_threshold": 0.20,
                "engine": "neural_network"
            },
            files={"image": ("genuine_microscopy.png", self.real_bytes, "image/png")}
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["status"], "SUCCESS")

        # 3. Decoding
        diag = data["upload_diagnostics"]
        self.assertTrue(diag["decoded_successfully"])
        self.assertGreater(diag["dimensions"]["width"], 0)
        self.assertGreater(diag["dimensions"]["height"], 0)

        # 4. Quality Assessment
        qm = data["quality_metrics"]
        self.assertGreater(qm["laplacian_variance"], 50.0)
        self.assertGreater(qm["mean_luminance"], 25.0)

        # 5. AI Inference & 7-step pipeline
        steps = data["pipeline_steps"]
        self.assertEqual(len(steps), 7)
        for s in steps:
            self.assertIn(s["status"], ["PASS", "COMPLETED"])

        # 6. Detection Overlays & 7. Classification & 8. Measurement
        particles = data["particles"]
        self.assertIsInstance(particles, list)
        if len(particles) > 0:
            p = particles[0]
            self.assertIn("bbox", p)
            self.assertEqual(len(p["bbox"]), 4)
            self.assertIn(p["class_name"], ["Fibre", "Fragment", "Film", "Pellet"])
            self.assertIn("physical", p)
            self.assertIsNotNone(p["physical"]["length_um"])
            self.assertIsNotNone(p["physical"]["estimated_mass_ug"])

        self.__class__.last_analysis_id = data["analysis_id"]
        self.__class__.last_particles = particles

    def test_task2_09_human_biologist_feedback_review(self):
        """Task 2.9: Test human review queue and feedback recording."""
        aid = getattr(self.__class__, "last_analysis_id", "demo_aid")
        res = client.post(
            "/api/feedback",
            json={
                "analysis_id": aid,
                "particle_id": "p_001",
                "action": "confirmed",
                "original_class": "Fragment",
                "verified_class": "Fragment",
                "notes": "Biologist verified under 40x stereomicroscopy."
            }
        )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["status"], "SUCCESS")

    def test_task2_10_csv_report_export_parity(self):
        """Task 2.10: Test CSV report export and parity with API values."""
        aid = getattr(self.__class__, "last_analysis_id", None)
        if not aid:
            self.skipTest("No prior analysis ID")
        res = client.post("/api/report", json={"analysis_id": aid, "format": "csv"})
        self.assertEqual(res.status_code, 200)
        self.assertIn("text/csv", res.headers["content-type"])
        csv_text = res.text
        self.assertIn("Particle_ID,Class,Confidence", csv_text)
        self.assertTrue("Chemical_Verification" in csv_text or "FTIR" in csv_text)

    def test_task2_11_html_audit_report_generation(self):
        """Task 2.11: Test HTML audit certificate with FTIR and regulatory notices."""
        aid = getattr(self.__class__, "last_analysis_id", None)
        if not aid:
            self.skipTest("No prior analysis ID")
        res = client.post("/api/report", json={"analysis_id": aid, "format": "html"})
        self.assertEqual(res.status_code, 200)
        self.assertIn("text/html", res.headers["content-type"])
        html_text = res.text
        self.assertIn("MICROCOUNT AI // ENVIRONMENTAL LABORATORY AUDIT REPORT", html_text)
        self.assertIn("FTIR", html_text)
        self.assertIn("Raman spectroscopy", html_text)
        self.assertIn("SEE THE INVISIBLE. MEASURE THE IMPACT.", html_text)

    # =========================================================================
    # TASK 3: NEGATIVE AND EDGE-CASE TESTING
    # =========================================================================

    def test_task3_01_composite_image_detection(self):
        """Edge Case 1: Multi-panel composite image triggers REQUIRES_FIELD_SELECTION."""
        np.random.seed(42)
        noise = np.random.normal(130, 20, (724, 2172)).astype(np.uint8)
        comp = cv2.cvtColor(noise, cv2.COLOR_GRAY2BGR)
        cv2.line(comp, (1086, 0), (1086, 724), (20, 20, 20), 4)
        _, enc = cv2.imencode(".png", comp)

        res = client.post(
            "/api/analyze",
            data={"calibration_um_per_px": 1.85, "confidence_threshold": 0.25},
            files={"image": ("composite_field.png", enc.tobytes(), "image/png")}
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["status"], "REQUIRES_FIELD_SELECTION")
        self.assertTrue(data["is_composite_detected"])
        self.assertEqual(len(data["particles"]), 0)
        self.assertEqual(data["pipeline_steps"][0]["status"], "REVIEW_REQUIRED")
        for s in data["pipeline_steps"][1:]:
            self.assertEqual(s["status"], "BLOCKED")

    def test_task3_02_composite_left_and_right_field_selection(self):
        """Edge Case 2: Cropped Left (FOV 1) and Right (FOV 2) fields pass inspection."""
        np.random.seed(42)
        noise = np.random.normal(130, 20, (724, 2172)).astype(np.uint8)
        comp = cv2.cvtColor(noise, cv2.COLOR_GRAY2BGR)
        cv2.line(comp, (1086, 0), (1086, 724), (20, 20, 20), 4)

        # Left panel: 0 to 1086
        left_crop = comp[:, :1086]
        _, enc_l = cv2.imencode(".png", left_crop)
        res_l = client.post(
            "/api/analyze",
            data={"calibration_um_per_px": 1.85, "confidence_threshold": 0.25},
            files={"image": ("composite_left.png", enc_l.tobytes(), "image/png")}
        )
        self.assertEqual(res_l.status_code, 200)
        self.assertEqual(res_l.json()["status"], "SUCCESS")

        # Right panel: 1086 to 2172
        right_crop = comp[:, 1086:]
        _, enc_r = cv2.imencode(".png", right_crop)
        res_r = client.post(
            "/api/analyze",
            data={"calibration_um_per_px": 1.85, "confidence_threshold": 0.25},
            files={"image": ("composite_right.png", enc_r.tobytes(), "image/png")}
        )
        self.assertEqual(res_r.status_code, 200)
        self.assertEqual(res_r.json()["status"], "SUCCESS")

    def test_task3_03_custom_rectangular_field_selection(self):
        """Edge Case 3: Custom rectangle crop passes and executes analysis."""
        np.random.seed(42)
        noise = np.random.normal(130, 20, (724, 2172)).astype(np.uint8)
        comp = cv2.cvtColor(noise, cv2.COLOR_GRAY2BGR)
        custom_crop = comp[100:600, 200:800] # 500x600 px
        _, enc_c = cv2.imencode(".png", custom_crop)
        res_c = client.post(
            "/api/analyze",
            data={"calibration_um_per_px": 1.85, "confidence_threshold": 0.25},
            files={"image": ("custom_fov.png", enc_c.tobytes(), "image/png")}
        )
        self.assertEqual(res_c.status_code, 200)
        self.assertEqual(res_c.json()["status"], "SUCCESS")

    def test_task3_04_underexposed_image_rejection(self):
        """Edge Case 4: Critically underexposed image (< 25 luminance) is rejected."""
        # Create an underexposed image with texture so focus variance >= 50, but mean luminance < 25
        dark = np.zeros((512, 512, 3), dtype=np.uint8)
        dark[::2, ::2] = 24
        dark[1::2, 1::2] = 24
        _, enc = cv2.imencode(".png", dark)
        res = client.post(
            "/api/analyze",
            data={"calibration_um_per_px": 1.85},
            files={"image": ("underexposed.png", enc.tobytes(), "image/png")}
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["status"], "REJECTED")
        self.assertIn("underexposed", data["rejection_reason"].lower())

    def test_task3_05_blurry_image_rejection(self):
        """Edge Case 5: Severely out-of-focus image (Laplacian variance < 50) is rejected."""
        flat = np.ones((512, 512, 3), dtype=np.uint8) * 135
        _, enc = cv2.imencode(".png", flat)
        res = client.post(
            "/api/analyze",
            data={"calibration_um_per_px": 1.85},
            files={"image": ("blurry.png", enc.tobytes(), "image/png")}
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["status"], "REJECTED")
        self.assertIn("blur", data["rejection_reason"].lower())

    def test_task3_06_unsupported_file_types(self):
        """Edge Case 6: Non-image files return HTTP 400."""
        text_payload = b"Hello, this is a plain text file, not a microscopy image."
        res = client.post(
            "/api/analyze",
            data={"calibration_um_per_px": 1.85},
            files={"image": ("sample.txt", text_payload, "text/plain")}
        )
        self.assertEqual(res.status_code, 400)
        self.assertIn("Unsupported", res.json()["detail"])

    def test_task3_07_corrupted_image_buffers(self):
        """Edge Case 7: Corrupted image buffers return HTTP 400."""
        corrupted_bytes = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR" + os.urandom(64)
        res = client.post(
            "/api/analyze",
            data={"calibration_um_per_px": 1.85},
            files={"image": ("corrupted.png", corrupted_bytes, "image/png")}
        )
        self.assertEqual(res.status_code, 400)
        self.assertIn("decode", res.json()["detail"].lower())

    def test_task3_08_zero_detection_result_handling(self):
        """Edge Case 8: Zero detections do not claim certified blank or clean water."""
        # Clean filter membrane with texture but no particle contours
        np.random.seed(101)
        clean_membrane = np.random.normal(160, 6, (512, 512)).astype(np.uint8)
        clean_bgr = cv2.cvtColor(clean_membrane, cv2.COLOR_GRAY2BGR)
        _, enc = cv2.imencode(".png", clean_bgr)
        res = client.post(
            "/api/analyze",
            data={"calibration_um_per_px": 1.85, "confidence_threshold": 0.95},
            files={"image": ("clean_substrate.png", enc.tobytes(), "image/png")}
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["status"], "SUCCESS")
        self.assertEqual(len(data["particles"]), 0)
        # Verify stats do NOT declare certified clean
        stats = data.get("statistics", {})
        self.assertFalse(stats.get("clean_filter_certified", False))

    def test_task3_09_missing_calibration_safeguard(self):
        """Edge Case 9: Uncalibrated upload (-1.0) withholds physical dimensions & masses."""
        res = client.post(
            "/api/analyze",
            data={"calibration_um_per_px": -1.0, "confidence_threshold": 0.20},
            files={"image": ("uncalibrated.png", self.real_bytes, "image/png")}
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["status"], "SUCCESS")
        for p in data["particles"]:
            phys = p.get("physical", {})
            self.assertIsNone(phys.get("length_um"))
            self.assertIsNone(phys.get("estimated_mass_ug"))
            self.assertIn("Uncalibrated", phys.get("size_bracket_label", ""))

    def test_task3_10_missing_model_fallback(self):
        """Edge Case 10: Fallback to OpenCV baseline when requested."""
        res = client.post(
            "/api/analyze",
            data={"calibration_um_per_px": 1.85, "engine": "opencv_baseline"},
            files={"image": ("fallback_cv.png", self.real_bytes, "image/png")}
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["status"], "SUCCESS")
        self.assertEqual(data["engine_used"], "OpenCV Morphometric Baseline")
        self.assertIn("OpenCV", data["detection_method"])

    def test_task3_11_report_withheld_on_unresolved_composite(self):
        """Edge Case 11: Scientific report is blocked (HTTP 400) on unresolved composite image."""
        np.random.seed(42)
        noise = np.random.normal(130, 20, (724, 2172)).astype(np.uint8)
        comp = cv2.cvtColor(noise, cv2.COLOR_GRAY2BGR)
        cv2.line(comp, (1086, 0), (1086, 724), (20, 20, 20), 4)
        _, enc = cv2.imencode(".png", comp)

        res = client.post(
            "/api/analyze",
            data={"calibration_um_per_px": 1.85},
            files={"image": ("comp_blocked.png", enc.tobytes(), "image/png")}
        )
        aid = res.json()["analysis_id"]

        # Attempt CSV export
        res_csv = client.post("/api/report", json={"analysis_id": aid, "format": "csv"})
        self.assertEqual(res_csv.status_code, 400)
        self.assertIn("withheld for unresolved composite images", res_csv.json()["detail"])

        # Attempt HTML export
        res_html = client.post("/api/report", json={"analysis_id": aid, "format": "html"})
        self.assertEqual(res_html.status_code, 400)
        self.assertIn("withheld for unresolved composite images", res_html.json()["detail"])

if __name__ == "__main__":
    unittest.main()
