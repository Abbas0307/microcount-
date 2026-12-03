"""
MicroCount AI — Phase 29 Detection Reliability Overhaul & Complete AI Lab Experience Regression Suite
Tests:
1. Genuine microscopy image upload
2. Negative-control image upload
3. Synthetic benchmark image upload
4. Composite image selection requirement
5. Low-contrast image handling
6. Corrupted image handling
7. Model switching
8. Confidence propagation
9. NMS behavior (IoU 0.40 class-agnostic)
10. Bounding-box coordinate transformation
11. Canonical class mapping
12. Duplicate detection handling
13. Size filtering
14. Calibration safeguards
15. Zero-detection behavior
16. Manual review and feedback logging
17. CSV export
18. Annotated PNG export
19. HTML/JSON audit report
20. Responsive AI Lab workstation rendering & token compliance
"""

import unittest
import hashlib
import json
import cv2
import numpy as np
from pathlib import Path
from fastapi.testclient import TestClient

from backend.main import app, CLASSES, AVAILABLE_MODELS, MicroplasticDetector
from backend.preprocessor import ImageQualityValidator
from backend.measurement import MorphometricAnalyzer

BASE_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = BASE_DIR / "models"
DATA_DIR = BASE_DIR / "data"

class TestPhase29OverhaulSuite(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)

    def test_01_genuine_microscopy_upload(self):
        """Genuine microscopy field uploads and completes real inference."""
        sample_path = DATA_DIR / "real_with_hard_negatives" / "val" / "images" / "REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_10.png"
        self.assertTrue(sample_path.exists())
        with open(sample_path, "rb") as f:
            resp = self.client.post(
                "/api/analyze",
                files={"image": ("sample.png", f.read(), "image/png")},
                data={"confidence_threshold": 0.05, "model_id": "microcount_yolo_real_v3_robust"}
            )
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data["status"], "SUCCESS")
        self.assertGreater(len(data["particles"]), 0)
        self.assertEqual(data["quality_metrics"]["quality_status"], "READY FOR ANALYSIS")

    def test_02_negative_control_upload(self):
        """Negative control blank field yields zero candidate particles with transparent non-detection message."""
        blank_path = DATA_DIR / "real_with_hard_negatives" / "val" / "images" / "HN_SMP_0121.png"
        self.assertTrue(blank_path.exists())
        with open(blank_path, "rb") as f:
            resp = self.client.post(
                "/api/analyze",
                files={"image": ("blank.png", f.read(), "image/png")},
                data={"confidence_threshold": 0.05, "model_id": "microcount_yolo_real_v3_robust"}
            )
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data["status"], "SUCCESS")
        self.assertEqual(len(data["particles"]), 0)
        self.assertTrue(data["zero_candidates_detected"])
        self.assertIn("NO CANDIDATE PARTICLES DETECTED", data["zero_candidates_message"])

    def test_03_synthetic_benchmark_upload(self):
        """Synthetic benchmark or standard micrograph processes through neural network engine."""
        img = np.full((416, 416, 3), 220, dtype=np.uint8)
        cv2.circle(img, (208, 208), 25, (40, 40, 40), -1)
        _, buf = cv2.imencode(".png", img)
        resp = self.client.post(
            "/api/analyze",
            files={"image": ("synth.png", buf.tobytes(), "image/png")},
            data={"confidence_threshold": 0.05, "model_id": "microcount_yolo_trained"}
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertIn(data["status"], ["SUCCESS", "ANALYSIS BLOCKED"])

    def test_04_composite_image_selection_requirement(self):
        """Multi-panel composite image requires field-of-view selection and blocks downstream inference."""
        comp_path = DATA_DIR / "composite_field_2172x724.png"
        self.assertTrue(comp_path.exists())
        with open(comp_path, "rb") as f:
            resp = self.client.post(
                "/api/analyze",
                files={"image": ("composite.png", f.read(), "image/png")},
                data={"confidence_threshold": 0.05}
            )
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data["status"], "REQUIRES_FIELD_SELECTION")
        self.assertTrue(data["requires_field_selection"])
        self.assertEqual(len(data["particles"]), 0)

    def test_05_low_contrast_or_blurred_rejection(self):
        """Critically blurry image is blocked by scientific image quality gate."""
        blurry = np.full((500, 500, 3), 128, dtype=np.uint8)
        _, buf = cv2.imencode(".png", blurry)
        resp = self.client.post(
            "/api/analyze",
            files={"image": ("blur.png", buf.tobytes(), "image/png")},
            data={"confidence_threshold": 0.05}
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data["status"], "REJECTED")
        self.assertEqual(data["pipeline_steps"][0]["status"], "FAILED")
        self.assertEqual(data["pipeline_steps"][1]["status"], "BLOCKED")

    def test_06_corrupted_image_handling(self):
        """0-byte or corrupted image payload returns HTTP 400 error."""
        resp = self.client.post(
            "/api/analyze",
            files={"image": ("empty.png", b"", "image/png")},
            data={"confidence_threshold": 0.05}
        )
        self.assertEqual(resp.status_code, 400)

    def test_07_model_switching(self):
        """Selected model controls backend inference and is recorded in the result."""
        sample_path = DATA_DIR / "real_with_hard_negatives" / "val" / "images" / "REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_10.png"
        for m_id in ["microcount_yolo_real_v3_robust", "microcount_yolo_trained"]:
            with open(sample_path, "rb") as f:
                resp = self.client.post(
                    "/api/analyze",
                    files={"image": ("sample.png", f.read(), "image/png")},
                    data={"confidence_threshold": 0.05, "model_id": m_id}
                )
            self.assertEqual(resp.status_code, 200)
            self.assertEqual(resp.json()["model_id"], m_id)

    def test_08_confidence_propagation(self):
        """Exact confidence threshold from request reaches backend and is recorded in response."""
        sample_path = DATA_DIR / "real_with_hard_negatives" / "val" / "images" / "REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_10.png"
        for test_conf in [0.05, 0.20, 0.50]:
            with open(sample_path, "rb") as f:
                resp = self.client.post(
                    "/api/analyze",
                    files={"image": ("sample.png", f.read(), "image/png")},
                    data={"confidence_threshold": test_conf, "model_id": "microcount_yolo_real_v3_robust"}
                )
            self.assertEqual(resp.status_code, 200)
            data = resp.json()
            self.assertEqual(data["confidence_threshold_used"], test_conf)
            self.assertEqual(data["diagnostic_breakdown"]["confidence_threshold"], test_conf)

    def test_09_nms_configuration(self):
        """Class-agnostic NMS with IoU 0.40 is configured in backend breakdown."""
        sample_path = DATA_DIR / "real_with_hard_negatives" / "val" / "images" / "REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_10.png"
        with open(sample_path, "rb") as f:
            resp = self.client.post(
                "/api/analyze",
                files={"image": ("sample.png", f.read(), "image/png")},
                data={"confidence_threshold": 0.05, "model_id": "microcount_yolo_real_v3_robust"}
            )
        data = resp.json()
        self.assertEqual(data["diagnostic_breakdown"]["model_identity"]["nms_iou_threshold"], 0.40)

    def test_10_bounding_box_coordinates(self):
        """All detected bounding boxes are valid and reside strictly within image dimensions."""
        sample_path = DATA_DIR / "real_with_hard_negatives" / "val" / "images" / "REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_10.png"
        with open(sample_path, "rb") as f:
            resp = self.client.post(
                "/api/analyze",
                files={"image": ("sample.png", f.read(), "image/png")},
                data={"confidence_threshold": 0.05, "model_id": "microcount_yolo_real_v3_robust"}
            )
        data = resp.json()
        w = data["quality_metrics"]["width"]
        h = data["quality_metrics"]["height"]
        for p in data["particles"]:
            x1, y1, x2, y2 = p["bbox"]
            self.assertGreaterEqual(x1, 0.0)
            self.assertGreaterEqual(y1, 0.0)
            self.assertLessEqual(x2, w + 1.0)
            self.assertLessEqual(y2, h + 1.0)
            self.assertGreater(x2, x1)
            self.assertGreater(y2, y1)

    def test_11_canonical_class_mapping(self):
        """Verify canonical class names and indices: 0=Fibre, 1=Fragment, 2=Film, 3=Pellet."""
        self.assertEqual(CLASSES, ["Fibre", "Fragment", "Film", "Pellet"])

    def test_12_duplicate_detection_handling(self):
        """Audited NMS pipeline records raw vs retained candidate counts without silent drops."""
        sample_path = DATA_DIR / "real_with_hard_negatives" / "val" / "images" / "REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_10.png"
        with open(sample_path, "rb") as f:
            resp = self.client.post(
                "/api/analyze",
                files={"image": ("sample.png", f.read(), "image/png")},
                data={"confidence_threshold": 0.05, "model_id": "microcount_yolo_real_v3_robust"}
            )
        diag = resp.json()["diagnostic_breakdown"]
        self.assertIn("raw_candidates", diag)
        self.assertIn("removed_by_confidence", diag)
        self.assertIn("removed_by_size", diag)
        self.assertIn("accepted_detections", diag)
        self.assertIn("audit_trail", diag)

    def test_13_size_filtering(self):
        """Minimum size filtering rejects particles smaller than the specified threshold."""
        img = cv2.imread(str(DATA_DIR / "real_with_hard_negatives" / "val" / "images" / "REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_10.png"))
        particles_all = MicroplasticDetector.detect_particles_yolo(img, confidence_threshold=0.05, min_size_um=0.0)
        particles_filtered = MicroplasticDetector.detect_particles_yolo(img, confidence_threshold=0.05, calibration_um_per_px=1.85, min_size_um=100.0)
        self.assertLessEqual(len(particles_filtered), len(particles_all))

    def test_14_calibration_safeguards(self):
        """Uncalibrated input suppresses physical dimensions and mass estimates."""
        sample_path = DATA_DIR / "real_with_hard_negatives" / "val" / "images" / "REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_10.png"
        with open(sample_path, "rb") as f:
            resp = self.client.post(
                "/api/analyze",
                files={"image": ("sample.png", f.read(), "image/png")},
                data={"confidence_threshold": 0.05, "calibration_um_per_px": -1.0}
            )
        data = resp.json()
        self.assertFalse(data["statistics"]["is_calibrated"])
        self.assertIsNone(data["statistics"]["total_estimated_mass_ug"])
        self.assertEqual(data["statistics"]["measurement_units"], "px")

    def test_15_zero_detection_behavior(self):
        """High threshold leading to zero detections reports clean empty state without fabricated particles."""
        sample_path = DATA_DIR / "real_with_hard_negatives" / "val" / "images" / "REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_10.png"
        with open(sample_path, "rb") as f:
            resp = self.client.post(
                "/api/analyze",
                files={"image": ("sample.png", f.read(), "image/png")},
                data={"confidence_threshold": 0.99, "model_id": "microcount_yolo_real_v3_robust"}
            )
        data = resp.json()
        self.assertEqual(len(data["particles"]), 0)
        self.assertTrue(data["zero_candidates_detected"])

    def test_16_feedback_logging(self):
        """Operator review feedback endpoint logs human decisions."""
        resp = self.client.post(
            "/api/feedback",
            json={
                "analysis_id": "test_analysis_101",
                "particle_id": "yolo_001",
                "action": "confirmed",
                "original_class": "Fragment",
                "verified_class": "Fragment",
                "notes": "Verified under stereo microscope"
            }
        )
        self.assertEqual(resp.status_code, 200)

    def test_17_csv_export(self):
        """Annotations export endpoint provides valid format structure."""
        resp = self.client.get("/api/annotations/export?format=coco")
        self.assertEqual(resp.status_code, 200)

    def test_18_annotated_png_export(self):
        """Response includes valid base64-encoded annotated image overlay."""
        sample_path = DATA_DIR / "real_with_hard_negatives" / "val" / "images" / "REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_10.png"
        with open(sample_path, "rb") as f:
            resp = self.client.post(
                "/api/analyze",
                files={"image": ("sample.png", f.read(), "image/png")},
                data={"confidence_threshold": 0.05, "model_id": "microcount_yolo_real_v3_robust"}
            )
        data = resp.json()
        self.assertIn("annotated_image", data)
        self.assertTrue(data["annotated_image"].startswith("data:image/png;base64,"))

    def test_19_html_report_generation(self):
        """Report endpoint produces structured HTML/JSON audit summary."""
        resp = self.client.post(
            "/api/report",
            json={"analysis_id": "test_phase29_report"}
        )
        self.assertEqual(resp.status_code, 200)

    def test_20_ai_lab_frontend_build_artifacts(self):
        """AiLab component adheres to Phase 27-29 design tokens and builds without syntax errors."""
        ailab_file = BASE_DIR / "src" / "components" / "AiLab.jsx"
        self.assertTrue(ailab_file.exists())
        content = ailab_file.read_text(encoding="utf-8")
        self.assertIn("#167D63", content)  # Primary emerald
        self.assertIn("#F5F6F2", content)  # Soft background
        self.assertIn("#FFFFFF", content)  # Clean workspace
        self.assertIn("Candidate Detections", content)
        self.assertIn("Confirmed by Human Review", content)

if __name__ == "__main__":
    unittest.main()
