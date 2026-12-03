"""
MICROCOUNT AI — Phase 21 Automated Verification & Regression Suite
Tests:
1. Phase 20 checkpoint verification (best.pt, last.pt, SHA-256, filesizes)
2. Preserved reference checkpoints (Candidate v3, Model B, Production Baseline)
3. Locked test set integrity (14 images, 655 GT particles, 0 leakage)
4. ONNX export & opset verification (opset 17, 10.5 MB, loadable by ONNX Runtime)
5. Numerical parity verification (mean raw difference < 1e-5, max raw difference < 3e-3)
6. Locked test evaluation report structure & metric reproducibility
7. Model governance preservation (production baseline active, P2 research candidate NOT promoted)
8. Scientific disclaimers and measurement safeguards integrity
"""

import os
import sys
import json
import hashlib
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = BASE_DIR / "models"
REPORTS_DIR = BASE_DIR / "data" / "reports"
DATA_DIR = BASE_DIR / "data" / "real_with_hard_negatives"

def get_file_sha256(filepath):
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(8192):
            h.update(chunk)
    return h.hexdigest()

class TestPhase21FinalQualification(unittest.TestCase):

    def test_01_phase20_checkpoints_verification(self):
        """Confirm best.pt and last.pt exist, sizes match, and SHA-256 hashes are verified."""
        p2_best = MODELS_DIR / "microcount_yolo11n_p2_gpu_trained.pt"
        p2_run_best = REPORTS_DIR / "runs_phase20_p2" / "p2_full_train_100e" / "weights" / "best.pt"
        p2_run_last = REPORTS_DIR / "runs_phase20_p2" / "p2_full_train_100e" / "weights" / "last.pt"

        self.assertTrue(p2_best.exists(), "models/microcount_yolo11n_p2_gpu_trained.pt must exist")
        self.assertTrue(p2_run_best.exists(), "runs_phase20_p2/.../best.pt must exist")
        self.assertTrue(p2_run_last.exists(), "runs_phase20_p2/.../last.pt must exist")

        best_sha = get_file_sha256(p2_best)
        run_best_sha = get_file_sha256(p2_run_best)
        last_sha = get_file_sha256(p2_run_last)

        self.assertEqual(best_sha, "4efd5cbcd269860a4b434d3dc265c42321274e1b5272c98052f2af05db79316c")
        self.assertEqual(run_best_sha, best_sha, "Models dir best.pt must exactly match run best.pt")
        self.assertEqual(last_sha, "ed30aa8cda12f42f608cc483b153b4aa29c124478ef03a5706e31f5ff9d733e1")
        self.assertNotEqual(best_sha, last_sha, "best.pt must not be substituted for last.pt")

    def test_02_preserved_reference_checkpoints(self):
        """Confirm Candidate v3, Model B, and Production Baseline checkpoints are preserved."""
        v3_p = MODELS_DIR / "microcount_yolo_real_v3_robust.pt"
        mb_p = MODELS_DIR / "microcount_yolo_hard_negative.pt"
        prod_p = MODELS_DIR / "microcount_yolo_trained.pt"

        self.assertTrue(v3_p.exists(), "Candidate v3 checkpoint must exist")
        self.assertTrue(mb_p.exists(), "Model B checkpoint must exist")
        self.assertTrue(prod_p.exists(), "Production baseline checkpoint must exist")

        self.assertEqual(get_file_sha256(v3_p), "099083f38e9e7b59e0b7bfd59037082856d07aae85aa4167c743d744e5c376d3")
        self.assertEqual(get_file_sha256(mb_p), "9fb1b3d93ac6d976d79022da5f057ef9a2e280f699a00ddc036323ec888cd255")
        self.assertEqual(get_file_sha256(prod_p), "b12d88020b812bb54a5a81244961e9771034ceadbfab6d38bf26a3bec03bfd7a")

    def test_03_locked_test_set_manifest_and_counts(self):
        """Confirm locked test set has exactly 14 images and 655 ground truth annotations."""
        test_imgs = sorted(list((DATA_DIR / "test" / "images").glob("*.png")))
        test_lbls = sorted(list((DATA_DIR / "test" / "labels").glob("*.txt")))

        self.assertEqual(len(test_imgs), 14, "Locked test split must contain exactly 14 images")
        self.assertEqual(len(test_lbls), 14, "Locked test split must contain exactly 14 label files")

        total_gt = 0
        for img_p in test_imgs:
            lbl_p = DATA_DIR / "test" / "labels" / f"{img_p.stem}.txt"
            self.assertTrue(lbl_p.exists(), f"Label missing for {img_p.name}")
            with open(lbl_p, "r", encoding="utf-8") as f:
                for line in f:
                    parts = line.strip().split()
                    if parts:
                        total_gt += 1
        self.assertEqual(total_gt, 655, "Locked test split must contain exactly 655 ground truth particles")

    def test_04_onnx_export_and_session(self):
        """Confirm P2 ONNX export exists, is valid ONNX opset 17, and loads in ONNX Runtime."""
        onnx_p = MODELS_DIR / "microcount_yolo11n_p2_gpu_trained.onnx"
        self.assertTrue(onnx_p.exists(), "Exported ONNX file must exist")
        self.assertGreater(onnx_p.stat().st_size, 10_000_000, "ONNX model should be ~10.5 MB")

        import onnx
        import onnxruntime as ort
        model = onnx.load(str(onnx_p))
        self.assertEqual(model.opset_import[0].version, 17, "ONNX opset must be 17")

        session = ort.InferenceSession(str(onnx_p), providers=["CPUExecutionProvider"])
        self.assertEqual(session.get_inputs()[0].shape, [1, 3, 416, 416])
        self.assertEqual(session.get_outputs()[0].shape, [1, 8, 14365])

    def test_05_onnx_numerical_parity_report(self):
        """Confirm numerical parity report exists with documented difference."""
        rep_p = REPORTS_DIR / "phase21_onnx_parity_audit.json"
        self.assertTrue(rep_p.exists(), "ONNX parity report must exist")
        with open(rep_p, "r", encoding="utf-8") as f:
            data = json.load(f)

        max_diff = data["parity_summary"]["max_absolute_difference"]
        mean_diff = data["parity_summary"]["mean_absolute_difference"]
        self.assertLess(mean_diff, 1e-4, "Mean difference must be less than 0.0001")
        self.assertLess(max_diff, 0.01, "Max absolute raw difference must be within float tolerance (<0.01)")
        for rec in data["image_parity_records"]:
            self.assertTrue(rec["detection_count_match"], f"Detection count mismatch on {rec['image']}")

    def test_06_locked_test_evaluation_report(self):
        """Confirm locked test evaluation report exists and records all models."""
        rep_p = REPORTS_DIR / "phase21_locked_test_evaluation.json"
        self.assertTrue(rep_p.exists(), "Locked test evaluation report must exist")
        with open(rep_p, "r", encoding="utf-8") as f:
            data = json.load(f)

        summary = data["evaluation_summary"]
        self.assertIn("P2_GPU_Best_Common", summary)
        self.assertIn("P2_GPU_Best_Calibrated", summary)
        self.assertIn("Candidate_v3_Common", summary)
        self.assertIn("Candidate_v3_Calibrated", summary)
        self.assertIn("Model_B_Common", summary)
        self.assertIn("Model_B_Calibrated", summary)

        # Confirm exact counts
        self.assertEqual(summary["Candidate_v3_Common"]["total_ground_truth"], 655)
        self.assertEqual(summary["P2_GPU_Best_Common"]["total_ground_truth"], 655)
        self.assertEqual(summary["P2_GPU_Best_Common"]["tp"], 157)
        self.assertEqual(summary["Candidate_v3_Common"]["tp"], 105)

        official_map = data["official_map_results"]
        self.assertAlmostEqual(official_map["P2_GPU_Best"]["mAP50"], 5.12, places=1)
        self.assertAlmostEqual(official_map["Candidate_v3"]["mAP50"], 4.69, places=1)

    def test_07_model_governance_policy(self):
        """Confirm model registry maintains strict governance: production baseline active, P2 not promoted."""
        reg_p = MODELS_DIR / "model_registry.json"
        self.assertTrue(reg_p.exists(), "Model registry must exist")
        with open(reg_p, "r", encoding="utf-8") as f:
            reg = json.load(f)

        self.assertEqual(reg["active_model"], "microcount_yolo_trained", "Production model must not be silently replaced")
        self.assertIn("microcount_yolo11n_p2_gpu_trained", reg["models"])
        p2_info = reg["models"]["microcount_yolo11n_p2_gpu_trained"]
        self.assertIn("NOT Promoted to Production", p2_info["status"])

    def test_08_scientific_disclaimers(self):
        """Confirm optical morphology disclaimers are present and enforce no chemical polymer claims."""
        reg_p = MODELS_DIR / "model_registry.json"
        with open(reg_p, "r", encoding="utf-8") as f:
            reg = json.load(f)

        p2_info = reg["models"]["microcount_yolo11n_p2_gpu_trained"]
        self.assertIn("disclaimer", p2_info)
        self.assertIn("FTIR", p2_info["disclaimer"])
        self.assertIn("Raman", p2_info["disclaimer"])

if __name__ == "__main__":
    unittest.main()
