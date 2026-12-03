"""
MicroCount AI — Phase 19 Unit Test Suite
Audits & Verifies:
1. Authoritative count metric reconciliation report integrity
2. Exact array-derived zero-prediction MAE = 46.7857, RMSE = 56.1751, Signed Bias = -46.7857
3. Mathematical resolution of the 65.34 vs 56.18 markdown transcription discrepancy
4. Per-image count table verification across all 14 locked test images (sum GT = 655)
5. Model count accuracy evaluation (Production Baseline, Candidate v3, Model B)
6. Controlled Comparisons A (conf=0.005) & B (validation-calibrated operating points)
7. GPU Colab package & script readiness (MicroCount_AI_Colab_Training.ipynb & microcount_colab_dataset.zip)
8. Frontend AiLab.jsx Phase 19 integration, reconciled badges, and color tokens
"""

import unittest
import os
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = BASE_DIR / "models"
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = DATA_DIR / "reports"
SRC_DIR = BASE_DIR / "src"
TRAINING_DIR = BASE_DIR / "training"

class TestPhase19Suite(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.report_path = REPORTS_DIR / "phase19_authoritative_count_reconciliation.json"
        if not cls.report_path.exists():
            raise FileNotFoundError(f"Missing authoritative report {cls.report_path}")
        with open(cls.report_path, "r", encoding="utf-8") as f:
            cls.data = json.load(f)

    def test_01_report_structure_and_disclaimer(self):
        """Verify report keys and scientific disclaimer presence."""
        expected_keys = [
            "task", "timestamp", "scientific_disclaimer",
            "theoretical_zero_prediction_derivation",
            "discrepancy_investigation",
            "authoritative_model_evaluations"
        ]
        for key in expected_keys:
            self.assertIn(key, self.data, f"Missing key '{key}' in phase 19 report")
        
        disclaimer = self.data["scientific_disclaimer"]
        self.assertIn("spectroscopy", disclaimer.lower())
        self.assertIn("morphology", disclaimer.lower())

    def test_02_zero_prediction_exact_derivation(self):
        """Verify mathematical derivation of zero-prediction MAE, RMSE, and Signed Bias."""
        zero_deriv = self.data["theoretical_zero_prediction_derivation"]
        self.assertEqual(zero_deriv["num_images"], 14)
        self.assertEqual(zero_deriv["total_ground_truth"], 655)
        self.assertEqual(zero_deriv["sum_of_squared_ground_truth"], 44179)

        # Exact formulas:
        # MAE = 655 / 14 = 46.785714...
        # RMSE = sqrt(44179 / 14) = 56.175108...
        # Signed Bias = -655 / 14 = -46.785714...
        self.assertAlmostEqual(zero_deriv["exact_mae"], 655 / 14, places=4)
        self.assertAlmostEqual(zero_deriv["exact_rmse"], (44179 / 14) ** 0.5, places=4)
        self.assertAlmostEqual(zero_deriv["exact_signed_bias"], -655 / 14, places=4)

    def test_03_rmse_discrepancy_resolution(self):
        """Verify mathematical resolution and cause of the 65.34 vs 56.18 discrepancy."""
        disc = self.data["discrepancy_investigation"]
        self.assertEqual(disc["investigated_figure"], 65.34)
        self.assertAlmostEqual(disc["authoritative_calculated_rmse"], 56.1751, places=3)
        self.assertAlmostEqual(disc["authoritative_calculated_mae"], 46.7857, places=3)
        self.assertIn("typographical transcription error", disc["root_cause_explanation"])

    def test_04_per_image_ground_truth_integrity(self):
        """Verify all 14 test images in per-image table sum to 655 ground truth particles."""
        models_eval = self.data["authoritative_model_evaluations"]
        zero_model = models_eval["zero_prediction_baseline"]
        per_image = zero_model["per_image_table"]
        
        self.assertEqual(len(per_image), 14)
        total_gt = sum(row["ground_truth_count"] for row in per_image)
        self.assertEqual(total_gt, 655)

        # Check known ground truth counts across 14 locked images
        gt_counts = [row["ground_truth_count"] for row in per_image]
        expected_counts = [20, 38, 18, 38, 69, 55, 21, 25, 55, 116, 110, 38, 13, 39]
        self.assertEqual(gt_counts, expected_counts)

    def test_05_candidate_v3_authoritative_metrics(self):
        """Verify Candidate v3 count metrics at default conf=0.005 and calibrated conf=0.040."""
        models_eval = self.data["authoritative_model_evaluations"]
        v3_hist = models_eval["candidate_v3_historical"]
        self.assertEqual(v3_hist["model_metadata"]["conf"], 0.005)
        self.assertAlmostEqual(v3_hist["calculated_metrics"]["count_mae"], 29.79, places=2)
        self.assertAlmostEqual(v3_hist["calculated_metrics"]["count_rmse"], 45.59, places=2)
        self.assertAlmostEqual(v3_hist["calculated_metrics"]["signed_bias"], -28.64, places=2)

        v3_cal = models_eval["candidate_v3_calibrated"]
        self.assertEqual(v3_cal["model_metadata"]["conf"], 0.040)
        self.assertAlmostEqual(v3_cal["calculated_metrics"]["count_mae"], 44.07, places=2)
        self.assertAlmostEqual(v3_cal["calculated_metrics"]["count_rmse"], 54.34, places=2)

    def test_06_model_b_authoritative_metrics(self):
        """Verify Model B count metrics at default conf=0.005 and calibrated conf=0.020."""
        models_eval = self.data["authoritative_model_evaluations"]
        mb_hist = models_eval["model_b_historical"]
        self.assertEqual(mb_hist["model_metadata"]["conf"], 0.005)
        self.assertAlmostEqual(mb_hist["calculated_metrics"]["count_mae"], 151.50, places=2)
        self.assertAlmostEqual(mb_hist["calculated_metrics"]["count_rmse"], 164.35, places=2)
        self.assertAlmostEqual(mb_hist["calculated_metrics"]["signed_bias"], 121.64, places=2)

        mb_cal = models_eval["model_b_calibrated"]
        self.assertEqual(mb_cal["model_metadata"]["conf"], 0.020)
        self.assertAlmostEqual(mb_cal["calculated_metrics"]["count_mae"], 48.14, places=2)
        self.assertAlmostEqual(mb_cal["calculated_metrics"]["count_rmse"], 56.76, places=2)
        self.assertAlmostEqual(mb_cal["calculated_metrics"]["signed_bias"], 7.71, places=2)

    def test_07_colab_gpu_artifacts_readiness(self):
        """Verify Google Colab training notebook and dataset package exist and are valid."""
        nb_path = TRAINING_DIR / "MicroCount_AI_Colab_Training.ipynb"
        zip_path = DATA_DIR / "microcount_colab_dataset.zip"
        
        self.assertTrue(nb_path.exists(), f"Missing {nb_path}")
        self.assertTrue(zip_path.exists(), f"Missing {zip_path}")
        self.assertGreater(zip_path.stat().st_size, 100 * 1024 * 1024)  # >100MB

        with open(nb_path, "r", encoding="utf-8") as f:
            nb_data = json.load(f)
        self.assertIn("cells", nb_data)
        self.assertGreater(len(nb_data["cells"]), 5)

    def test_08_frontend_ailab_phase19_reconciliation(self):
        """Verify AiLab.jsx includes Phase 19 headers, reconciled RMSE 56.18, and design tokens."""
        ailab_path = SRC_DIR / "components" / "AiLab.jsx"
        self.assertTrue(ailab_path.exists(), f"Missing {ailab_path}")
        with open(ailab_path, "r", encoding="utf-8") as f:
            content = f.read()

        # Check headers and badges
        self.assertIn("PHASE 19 AUDIT:", content)
        self.assertIn("COUNT RMSE RECONCILED: 56.18", content)
        self.assertIn("#B7F000", content)  # Acidic lime
        self.assertIn("#2457E6", content)  # Cobalt blue
        self.assertIn("#080B0C", content)  # Midnight black

if __name__ == "__main__":
    unittest.main()
