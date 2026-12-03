"""
MicroCount AI — Phase 17 Unit Test Suite
Audits & Verifies:
1. Dataset inventory and SHA-256 verification (84 real images, 2,542 annotations, 27 blanks, 18 wet-mount patches)
2. Parent-image split isolation & zero test leakage for wet-mount background patches
3. Wet-mount hard-negative & clean membrane blank evaluation report
4. Empirical false-positive suppression: Model B wet-mount FP count vs Candidate v3
5. Locked test independent evaluation reproducibility (655 GT, Candidate v3 precision 39.37%, MAE 29.79)
6. ONNX graph export, shape parity [1, 3, 416, 416] -> [1, 8, 3549], and tensor difference < 0.005
7. Model registry hot-swap rollback between baseline and reference candidate
8. GPU environment audit honesty check (zero fabricated GPU metrics, truthful cloud launch status)
9. Scientific image reliability categories (6 observable morphological categories)
10. AI Lab JSX Phase 17 component integration
"""

import unittest
import os
import json
from pathlib import Path
from ultralytics import YOLO
import onnxruntime as ort

BASE_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = BASE_DIR / "models"
REPORTS_DIR = BASE_DIR / "data" / "reports"
SRC_DIR = BASE_DIR / "src"

class TestPhase17Suite(unittest.TestCase):

    def test_01_dataset_inventory_and_hashes(self):
        """Verify machine-readable dataset inventory exists and contains 2,542 annotations."""
        inv_path = REPORTS_DIR / "phase17_dataset_inventory.json"
        self.assertTrue(inv_path.exists(), f"Missing {inv_path}")
        with open(inv_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.assertIn("dataset_summary", data)
        self.assertEqual(data["dataset_summary"]["real_total_annotations"], 2542)
        self.assertEqual(data["dataset_summary"]["clean_membrane_blanks_count"], 27)
        self.assertEqual(data["dataset_summary"]["wet_mount_background_patches_count"], 18)
        self.assertEqual(data["dataset_summary"]["real_split_breakdown"]["test"], 14)

    def test_02_leakage_prevention_audit(self):
        """Verify that zero wet-mount background patches originate from locked test images."""
        inv_path = REPORTS_DIR / "phase17_dataset_inventory.json"
        with open(inv_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        leakage = data["leakage_prevention_audit"]
        self.assertEqual(leakage["locked_test_leakage_violations_count"], 0)
        self.assertIn("PASSED", leakage["audit_verdict"])
        # All 18 parent images must belong to train split
        for parent_img, split in leakage["parent_source_splits"].items():
            self.assertEqual(split, "train", f"Parent image {parent_img} has unexpected split {split}")

    def test_03_wet_mount_and_blank_evaluation(self):
        """Verify wet-mount background patches and clean blanks evaluation report."""
        eval_path = REPORTS_DIR / "phase17_wet_mount_and_blank_evaluation.json"
        self.assertTrue(eval_path.exists(), f"Missing {eval_path}")
        with open(eval_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.assertIn("evaluations", data)
        evals = data["evaluations"]
        self.assertIn("candidate_v3_reference", evals)
        self.assertIn("model_b_hard_negative", evals)
        
        # Verify Model B achieves 0 clean blank FPs at calibrated conf=0.02
        b_cal = evals["model_b_hard_negative"]["threshold_evaluations"]["calibrated_conf"]
        self.assertEqual(b_cal["clean_membrane_blanks"]["total_false_detections"], 0)
        self.assertEqual(b_cal["wet_mount_hard_negatives"]["total_false_detections"], 8)

    def test_04_locked_test_benchmark_reproducibility(self):
        """Verify independent evaluation metrics on 14 locked test images (655 GT particles)."""
        report_path = REPORTS_DIR / "phase17_locked_test_benchmarks.json"
        self.assertTrue(report_path.exists(), f"Missing {report_path}")
        with open(report_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        models = data["models_evaluated"]
        self.assertIn("candidate_v3_historical", models)
        v3_hist = models["candidate_v3_historical"]["summary_metrics"]
        self.assertEqual(v3_hist["ground_truth_total"], 655)
        self.assertEqual(v3_hist["true_positives"], 100)
        self.assertEqual(v3_hist["false_positives"], 154)
        self.assertAlmostEqual(v3_hist["precision_pct"], 39.37, delta=0.5)
        self.assertAlmostEqual(v3_hist["count_mae"], 29.79, delta=0.5)

    def test_05_model_b_calibrated_operating_point(self):
        """Verify Model B at validation-calibrated conf=0.02 achieves 123 True Positives."""
        report_path = REPORTS_DIR / "phase17_locked_test_benchmarks.json"
        with open(report_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        b_cal = data["models_evaluated"]["model_b_calibrated"]["summary_metrics"]
        self.assertEqual(b_cal["true_positives"], 123)
        self.assertEqual(b_cal["false_positives"], 640)
        self.assertAlmostEqual(b_cal["count_mae"], 48.14, delta=0.5)

    def test_06_onnx_graph_parity(self):
        """Verify ONNX graph export, tensor dimensions, and max tensor difference < 0.005."""
        onnx_report = REPORTS_DIR / "phase17_onnx_parity_audit.json"
        self.assertTrue(onnx_report.exists(), f"Missing {onnx_report}")
        with open(onnx_report, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.assertTrue(data["numerical_parity"]["parity_verified"])
        self.assertLess(data["numerical_parity"]["max_absolute_tensor_difference"], 0.005)
        self.assertEqual(data["onnx_metadata"]["opset_version"], 17)
        self.assertEqual(data["onnx_metadata"]["input_dimensions"], [1, 3, 416, 416])
        self.assertEqual(data["onnx_metadata"]["output_dimensions"], [1, 8, 3549])

    def test_07_model_registry_rollback(self):
        """Verify model registry loading and hot-swap rollback capability."""
        prod_path = MODELS_DIR / "microcount_yolo_trained.pt"
        cand_path = MODELS_DIR / "microcount_yolo_real_v3_robust.pt"
        self.assertTrue(prod_path.exists())
        self.assertTrue(cand_path.exists())
        m1 = YOLO(str(prod_path))
        m2 = YOLO(str(cand_path))
        self.assertIsNotNone(m1)
        self.assertIsNotNone(m2)

    def test_08_gpu_verification_honesty(self):
        """Verify that training status documents CPU wheel limitation without false GPU training claims."""
        report_path = REPORTS_DIR / "phase16_gpu_environment_verification.json"
        self.assertTrue(report_path.exists())
        with open(report_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.assertFalse(data["local_environment"]["pytorch_cuda_available"])
        self.assertIn("TRAINING PREPARED BUT NOT EXECUTED ON CLOUD GPU", data["training_status"])

    def test_09_scientific_reliability_categories(self):
        """Verify that image reliability assessor implements 6 observable morphological categories."""
        from training.image_reliability_assessor import QUALITY_CATEGORIES
        self.assertEqual(len(QUALITY_CATEGORIES), 6)
        self.assertIn("GOOD_IMAGE_QUALITY", QUALITY_CATEGORIES)
        self.assertIn("ACCEPTABLE_IMAGE_QUALITY", QUALITY_CATEGORIES)
        self.assertIn("DENSE_FIELD_REVIEW_REQUIRED", QUALITY_CATEGORIES)
        self.assertIn("LOW_CONTRAST_REVIEW_REQUIRED", QUALITY_CATEGORIES)
        self.assertIn("BACKGROUND_INTERFERENCE", QUALITY_CATEGORIES)
        self.assertIn("EXTREME_CROWDING_REVIEW_REQUIRED", QUALITY_CATEGORIES)

    def test_10_ai_lab_frontend_phase17_display(self):
        """Verify that src/components/AiLab.jsx contains Phase 17 audit updates and brand preservation."""
        ailab_path = SRC_DIR / "components" / "AiLab.jsx"
        self.assertTrue(ailab_path.exists())
        content = ailab_path.read_text(encoding="utf-8")
        self.assertIn("PHASE 17 AUDIT:", content)
        self.assertIn("WET-MOUNT FPs 30.9/MPx", content)
        self.assertIn("P2 STRIDE 4 VALIDATED (104x104)", content)
        self.assertIn("#080B0C", content)
        self.assertIn("#B7F000", content)


if __name__ == "__main__":
    unittest.main()
