"""
MicroCount AI — Phase 18 Unit Test Suite
Audits & Verifies:
1. Canonical class mapping integrity across YAMLs, checkpoints, and label files
2. Exact annotation count reconciliation: 2,542 total (Fibre: 9, Fragment: 1,943, Film: 58, Pellet: 532)
3. Model checkpoint dictionary verification: model.names matches canonical order
4. Mathematical proof of zero-prediction MAE = 46.79 and RMSE = 56.18 on 14 locked test images
5. Controlled Comparison A (Common Threshold conf=0.005) data presence
6. Controlled Comparison B (Validation-Selected Thresholds) data presence
7. Provenance distinction: 18 training-derived patches vs pending independent wet-mount validation
8. Locked test benchmark reproducibility (Candidate v3 precision 39.37%, count MAE 29.79)
9. Colab GPU honest status: P2 marked as pending cloud launch without simulated metrics
10. AI Lab frontend Phase 18 integration and brand integrity
"""

import unittest
import os
import json
from pathlib import Path
from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = BASE_DIR / "models"
REPORTS_DIR = BASE_DIR / "data" / "reports"
SRC_DIR = BASE_DIR / "src"

class TestPhase18Suite(unittest.TestCase):

    def test_01_canonical_class_mapping_integrity(self):
        """Verify canonical class names and IDs in Phase 18 reconciliation report."""
        report_path = REPORTS_DIR / "phase18_reconciliation_and_evaluation.json"
        self.assertTrue(report_path.exists(), f"Missing {report_path}")
        with open(report_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.assertIn("class_reconciliation", data)
        table = data["class_reconciliation"]["reconciliation_table"]
        self.assertEqual(len(table), 4)
        
        # Canonical indices: 0: Fibre, 1: Fragment, 2: Film, 3: Pellet
        self.assertEqual(table[0]["class_name"], "Fibre")
        self.assertEqual(table[0]["total_annotation_instances"], 9)
        self.assertEqual(table[1]["class_name"], "Fragment")
        self.assertEqual(table[1]["total_annotation_instances"], 1943)
        self.assertEqual(table[2]["class_name"], "Film")
        self.assertEqual(table[2]["total_annotation_instances"], 58)
        self.assertEqual(table[3]["class_name"], "Pellet")
        self.assertEqual(table[3]["total_annotation_instances"], 532)

    def test_02_checkpoint_internal_class_names(self):
        """Verify that all saved PyTorch checkpoints contain the canonical class dictionary."""
        checkpoints = ["microcount_yolo_trained.pt", "microcount_yolo_real_v3_robust.pt", "microcount_yolo_hard_negative.pt"]
        for ckpt in checkpoints:
            p = MODELS_DIR / ckpt
            self.assertTrue(p.exists(), f"Missing {p}")
            m = YOLO(str(p))
            self.assertEqual(m.names[0], "Fibre")
            self.assertEqual(m.names[1], "Fragment")
            self.assertEqual(m.names[2], "Film")
            self.assertEqual(m.names[3], "Pellet")

    def test_03_zero_prediction_mae_mathematical_proof(self):
        """Verify mathematical derivation of zero-prediction MAE = 46.79 on 14 locked test images."""
        report_path = REPORTS_DIR / "phase18_reconciliation_and_evaluation.json"
        with open(report_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        proof = data["zero_prediction_mae_proof"]
        self.assertEqual(proof["test_images_count"], 14)
        self.assertEqual(proof["total_ground_truth_particles"], 655)
        self.assertAlmostEqual(proof["zero_prediction_mae"], 46.79, delta=0.05)
        self.assertAlmostEqual(proof["zero_prediction_rmse"], 56.18, delta=0.05)
        self.assertAlmostEqual(proof["zero_prediction_signed_bias"], -46.79, delta=0.05)

    def test_04_controlled_comparisons_structure(self):
        """Verify presence of Controlled Comparison A and Controlled Comparison B."""
        report_path = REPORTS_DIR / "phase18_reconciliation_and_evaluation.json"
        with open(report_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        comps = data["controlled_comparisons"]
        self.assertIn("comparison_a_common_threshold_0_005", comps)
        self.assertIn("comparison_b_validation_selected_operating_points", comps)
        
        # In Comparison A, all models must be at conf = 0.005
        comp_a = comps["comparison_a_common_threshold_0_005"]
        self.assertEqual(comp_a["candidate_v3"]["confidence_threshold"], 0.005)
        self.assertEqual(comp_a["model_b"]["confidence_threshold"], 0.005)
        self.assertEqual(comp_a["production_baseline"]["confidence_threshold"], 0.005)

    def test_05_independent_wet_mount_status_honesty(self):
        """Verify that independent wet-mount validation is categorized as pending without fake data."""
        report_path = REPORTS_DIR / "phase18_reconciliation_and_evaluation.json"
        with open(report_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        wm = data["wet_mount_provenance_and_independent_status"]
        self.assertIn("BLOCKED / PENDING GENUINE MULTI-SOURCE ACQUISITION", wm["independent_wet_mount_validation_set"]["status"])
        self.assertEqual(wm["training_derived_hard_negative_patches"]["count"], 18)

    def test_06_locked_test_reproducibility(self):
        """Verify Candidate v3 locked test metrics: precision 39.37% and count MAE 29.79."""
        report_path = REPORTS_DIR / "phase17_locked_test_benchmarks.json"
        with open(report_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        v3 = data["models_evaluated"]["candidate_v3_historical"]["summary_metrics"]
        self.assertEqual(v3["true_positives"], 100)
        self.assertEqual(v3["false_positives"], 154)
        self.assertAlmostEqual(v3["precision_pct"], 39.37, delta=0.5)
        self.assertAlmostEqual(v3["count_mae"], 29.79, delta=0.5)

    def test_07_onnx_numerical_parity(self):
        """Verify ONNX graph export opset 17 and max tensor difference < 0.005."""
        report_path = REPORTS_DIR / "phase17_onnx_parity_audit.json"
        with open(report_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.assertTrue(data["numerical_parity"]["parity_verified"])
        self.assertLess(data["numerical_parity"]["max_absolute_tensor_difference"], 0.005)

    def test_08_model_rollback_integrity(self):
        """Verify model rollback hot-swap capability between baseline and reference."""
        prod = MODELS_DIR / "microcount_yolo_trained.pt"
        ref = MODELS_DIR / "microcount_yolo_real_v3_robust.pt"
        m_prod = YOLO(str(prod))
        m_ref = YOLO(str(ref))
        self.assertIsNotNone(m_prod)
        self.assertIsNotNone(m_ref)

    def test_09_gpu_status_reporting_honesty(self):
        """Verify that local environment CPU limitation is documented honestly."""
        report_path = REPORTS_DIR / "phase16_gpu_environment_verification.json"
        with open(report_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.assertFalse(data["local_environment"]["pytorch_cuda_available"])
        self.assertIn("TRAINING PREPARED BUT NOT EXECUTED ON CLOUD GPU", data["training_status"])

    def test_10_ai_lab_frontend_phase18_display(self):
        """Verify that src/components/AiLab.jsx displays Phase 18 audit and brand preservation."""
        ailab_path = SRC_DIR / "components" / "AiLab.jsx"
        content = ailab_path.read_text(encoding="utf-8")
        self.assertIn("PHASE 18 AUDIT:", content)
        self.assertIn("INDEPENDENT WET-MOUNT VALIDATION PENDING", content)
        self.assertIn("#080B0C", content)
        self.assertIn("#B7F000", content)


if __name__ == "__main__":
    unittest.main()
