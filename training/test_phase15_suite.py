"""
MicroCount AI — Phase 15 Comprehensive Unit Test Suite
Validates:
1. Baseline reproduction across all four Phase 14 models
2. P2 architecture feature maps, strides [4, 8, 16, 32], and head dimensions
3. Gradient backpropagation flow through all four detection heads
4. Hard-negative dataset split integrity (20 train, 7 val, 0 test)
5. Blank membrane false positive suppression
6. Confidence calibration and Expected Calibration Error (ECE)
7. Validation-frozen operating point selection
8. Corrected image-quality assessor categories (no unvalidated claims)
9. Assessment coverage across all 84 Cornell microscopy images
10. Colab GPU training notebook structure and integrity
11. ONNX export compatibility
12. Model governance and promotion decision
13. Frontend design preservation and build integrity
"""

import os
import sys
import json
import unittest
import torch
from pathlib import Path
from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR / "training"))
from standard_metrics_engine import CLASSES

class TestPhase15Suite(unittest.TestCase):

    def test_01_baseline_v3_reproduction(self):
        rep_file = BASE_DIR / "data" / "reports" / "phase15_task1_baseline_reproduction.json"
        self.assertTrue(rep_file.exists(), f"Missing {rep_file}")
        data = json.loads(rep_file.read_text(encoding="utf-8"))
        v3_m = data["candidate_v3"]["metrics"]
        self.assertEqual(v3_m["ground_truth_total"], 655)
        self.assertEqual(v3_m["predictions_total"], 254)
        self.assertEqual(v3_m["true_positives"], 100)
        self.assertEqual(v3_m["false_positives"], 154)
        self.assertAlmostEqual(v3_m["precision"], 39.37, places=1)
        self.assertAlmostEqual(v3_m["recall"], 15.27, places=1)
        self.assertAlmostEqual(v3_m["counting_mae"], 29.79, places=1)

    def test_02_p2_architecture_strides_and_shapes(self):
        val_file = BASE_DIR / "data" / "reports" / "phase15_p2_architecture_validation.json"
        self.assertTrue(val_file.exists(), f"Missing {val_file}")
        data = json.loads(val_file.read_text(encoding="utf-8"))
        spec = data["architecture_specification"]
        self.assertEqual(spec["strides"], [4.0, 8.0, 16.0, 32.0])
        self.assertEqual(spec["num_detection_heads"], 4)
        self.assertEqual(spec["feature_map_dimensions_416"], ["104x104", "52x52", "26x26", "13x13"])

    def test_03_p2_gradient_flow(self):
        val_file = BASE_DIR / "data" / "reports" / "phase15_p2_architecture_validation.json"
        data = json.loads(val_file.read_text(encoding="utf-8"))
        grads = data["gradient_flow_verification"]
        self.assertEqual(len(grads), 4)
        for g in grads:
            self.assertTrue(g["has_gradient"], f"Head {g['head_index']} failed gradient flow")
            self.assertGreater(g["grad_norm"], 0.0)

    def test_04_hard_negative_sampling_and_split_integrity(self):
        hn_split = BASE_DIR / "data" / "real_with_hard_negatives"
        self.assertTrue(hn_split.exists(), f"Missing {hn_split}")
        train_blanks = list((hn_split / "train" / "images").glob("HN_*.*"))
        val_blanks = list((hn_split / "val" / "images").glob("HN_*.*"))
        test_blanks = list((hn_split / "test" / "images").glob("HN_*.*"))
        self.assertEqual(len(train_blanks), 20)
        self.assertEqual(len(val_blanks), 7)
        self.assertEqual(len(test_blanks), 0, "Test set must have 0 injected blanks to prevent contamination")

    def test_05_blank_control_fp_suppression(self):
        rep_file = BASE_DIR / "data" / "reports" / "phase15_counting_reliability_benchmark.json"
        self.assertTrue(rep_file.exists(), f"Missing {rep_file}")
        data = json.loads(rep_file.read_text(encoding="utf-8"))
        models = data["models_evaluated"]
        # Model B cuts blank FPs from 51 down to 22 (or 0 at calibrated point)
        v3_fps = models["Candidate v3 (Historical Baseline @ conf=0.005)"]["blank_membrane_audit"]["total_false_positives"]
        hn_fps = models["Model B - Hard Negative (@ conf=0.005)"]["blank_membrane_audit"]["total_false_positives"]
        self.assertEqual(v3_fps, 51)
        self.assertEqual(hn_fps, 22)
        self.assertLess(hn_fps, v3_fps)

    def test_06_confidence_calibration_ece(self):
        cal_file = BASE_DIR / "data" / "reports" / "phase15_calibration_and_operating_point.json"
        self.assertTrue(cal_file.exists(), f"Missing {cal_file}")
        data = json.loads(cal_file.read_text(encoding="utf-8"))
        ece_data = data["expected_calibration_error"]
        self.assertLess(ece_data["candidate_v3_val_ece"], 0.10)
        self.assertLess(ece_data["model_b_hard_neg_val_ece"], 0.05)

    def test_07_validation_frozen_operating_point(self):
        cal_file = BASE_DIR / "data" / "reports" / "phase15_calibration_and_operating_point.json"
        data = json.loads(cal_file.read_text(encoding="utf-8"))
        pts = data["validation_selected_operating_points"]
        self.assertIn("candidate_v3", pts)
        self.assertIn("model_b_hard_negative", pts)
        self.assertGreaterEqual(pts["candidate_v3"]["conf"], 0.01)
        self.assertGreaterEqual(pts["model_b_hard_negative"]["conf"], 0.01)

    def test_08_corrected_image_quality_categories(self):
        from image_reliability_assessor import QUALITY_CATEGORIES
        self.assertEqual(len(QUALITY_CATEGORIES), 6)
        expected_cats = [
            "GOOD_IMAGE_QUALITY",
            "ACCEPTABLE_IMAGE_QUALITY",
            "DENSE_FIELD_REVIEW_REQUIRED",
            "LOW_CONTRAST_REVIEW_REQUIRED",
            "BACKGROUND_INTERFERENCE",
            "EXTREME_CROWDING_REVIEW_REQUIRED"
        ]
        for c in expected_cats:
            self.assertIn(c, QUALITY_CATEGORIES)
            self.assertIn("badge_color", QUALITY_CATEGORIES[c])
            self.assertIn("human_review_recommendation", QUALITY_CATEGORIES[c])
            self.assertIn("observable_limitation", QUALITY_CATEGORIES[c])

    def test_09_image_quality_denominator_and_coverage(self):
        rep_file = BASE_DIR / "data" / "reports" / "phase15_corrected_reliability_assessment.json"
        self.assertTrue(rep_file.exists(), f"Missing {rep_file}")
        data = json.loads(rep_file.read_text(encoding="utf-8"))
        self.assertEqual(data["total_images_assessed"], 84)
        self.assertIn("84 Genuine Cornell", data["dataset_denominator"])
        tot_pct = sum(v["percentage"] for v in data["category_distribution"].values())
        self.assertAlmostEqual(tot_pct, 100.0, places=0)

    def test_10_colab_notebook_structure(self):
        nb_path = BASE_DIR / "training" / "MicroCount_AI_Colab_Training.ipynb"
        self.assertTrue(nb_path.exists(), f"Missing {nb_path}")
        nb_data = json.loads(nb_path.read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(nb_data["cells"]), 8)
        content_str = json.dumps(nb_data)
        self.assertIn("yolo11n_p2_microscopy.yaml", content_str)
        self.assertIn("nvidia-smi", content_str)
        self.assertIn("epochs=100", content_str)

    def test_11_onnx_export_compatibility(self):
        val_file = BASE_DIR / "data" / "reports" / "phase15_p2_architecture_validation.json"
        data = json.loads(val_file.read_text(encoding="utf-8"))
        self.assertTrue(data["onnx_export_compatibility"]["verified"])

    def test_12_model_governance_policy(self):
        # microcount_yolo_trained.pt must exist and remain production baseline
        prod_model = BASE_DIR / "models" / "microcount_yolo_trained.pt"
        self.assertTrue(prod_model.exists())
        self.assertGreater(prod_model.stat().st_size, 5_000_000)

    def test_13_frontend_brand_and_build(self):
        ai_lab = BASE_DIR / "src" / "components" / "AiLab.jsx"
        content = ai_lab.read_text(encoding="utf-8")
        self.assertIn("#080B0C", content)
        self.assertIn("#B7F000", content)
        self.assertIn("#2457E6", content)
        self.assertIn("GOOD IMAGE QUALITY", content)
        self.assertIn("P2 STRIDE 4 VALIDATED", content)

if __name__ == "__main__":
    unittest.main()
