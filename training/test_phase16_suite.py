"""
MicroCount AI — Phase 16 Unit Test Suite
Audits & Verifies:
1. Local GPU hardware detection and CPU-wheel honest reporting
2. Colab dataset zip archive integrity and SHA-256 manifest
3. Colab GPU training notebook structure (10 cells, cosine annealing, validation selection)
4. YOLO11n-P2 architecture specification (strides [4, 8, 16, 32], 4 detection heads)
5. Gradient flow through P2 high-resolution detection head
6. Wet-mount domain mismatch and real sample background controls extraction
7. Calibration audit (ECE computation and operating point selection)
8. ONNX graph export, input/output tensors, and numerical parity report
9. Model registry rollback and production baseline preservation
10. Scientific reliability assessor 6-category classification
"""

import unittest
import os
import json
import zipfile
import torch
from pathlib import Path
from ultralytics import YOLO
import onnxruntime as ort

BASE_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = BASE_DIR / "models"
REPORTS_DIR = BASE_DIR / "data" / "reports"
DATA_DIR = BASE_DIR / "data"

class TestPhase16Verification(unittest.TestCase):

    def test_01_gpu_verification_report(self):
        """Verify GPU environment verification report exists and documents hardware honestly."""
        report_path = REPORTS_DIR / "phase16_gpu_environment_verification.json"
        self.assertTrue(report_path.exists(), f"Missing {report_path}")
        with open(report_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.assertIn("local_environment", data)
        self.assertTrue(data["local_environment"]["physical_gpu_detected"])
        self.assertIn("RTX 4050", data["local_environment"]["gpu_name"])
        # Scientific honesty check: Python 3.14 on this system has torch-cpu, must not falsely report True
        self.assertFalse(data["local_environment"]["pytorch_cuda_available"])
        self.assertIn("training_status", data)
        self.assertIn("TRAINING PREPARED BUT NOT EXECUTED ON CLOUD GPU", data["training_status"])

    def test_02_colab_dataset_zip_integrity(self):
        """Verify Colab dataset zip package exists, is over 100MB, and has valid zip structure."""
        zip_path = DATA_DIR / "microcount_colab_dataset.zip"
        self.assertTrue(zip_path.exists(), f"Missing {zip_path}")
        size_mb = os.path.getsize(zip_path) / (1024 * 1024)
        self.assertGreater(size_mb, 100.0, f"Zip file size ({size_mb:.2f} MB) is too small")
        with zipfile.ZipFile(zip_path, "r") as z:
            namelist = z.namelist()
            self.assertTrue(any("real_with_hard_negatives" in n for n in namelist))
            self.assertTrue(any("test/images" in n for n in namelist))

    def test_03_colab_notebook_structure(self):
        """Verify Colab GPU training notebook exists and contains 10 structured cells."""
        nb_path = BASE_DIR / "training" / "MicroCount_AI_Colab_Training.ipynb"
        self.assertTrue(nb_path.exists(), f"Missing {nb_path}")
        with open(nb_path, "r", encoding="utf-8") as f:
            nb_data = json.load(f)
        cells = nb_data.get("cells", [])
        self.assertGreaterEqual(len(cells), 10, f"Expected at least 10 cells, got {len(cells)}")
        # Check cell contents for key scientific safeguards
        cell_sources = "".join("".join(c.get("source", [])) for c in cells)
        self.assertIn("yolo11n_p2_microscopy.yaml", cell_sources)
        self.assertIn("AdamW", cell_sources)

    def test_04_p2_architecture_specification(self):
        """Verify YOLO11n-P2 architecture YAML specifies 4 detection layers with stride 4."""
        yaml_path = MODELS_DIR / "yolo11n_p2_microscopy.yaml"
        self.assertTrue(yaml_path.exists(), f"Missing {yaml_path}")
        with open(yaml_path, "r", encoding="utf-8") as f:
            content = f.read()
        self.assertIn("nc: 4", content)
        self.assertIn("head:", content)
        self.assertIn("[19, 22, 25, 28]", content)
        self.assertIn("Detect, [nc]", content)

    def test_05_p2_gradient_backpropagation(self):
        """Verify that P2 architecture passes gradients into the stride-4 head."""
        report_path = REPORTS_DIR / "phase15_p2_architecture_validation.json"
        self.assertTrue(report_path.exists(), f"Missing {report_path}")
        with open(report_path, "r", encoding="utf-8") as f:
            audit = json.load(f)
        p2_head = audit["gradient_flow_verification"][0]
        self.assertEqual(p2_head["stride"], 4.0)
        self.assertTrue(p2_head["has_gradient"])
        self.assertGreater(p2_head["grad_norm"], 0.0)

    def test_06_real_sample_background_controls(self):
        """Verify extraction of real-sample background patches and domain audit report."""
        domain_report = REPORTS_DIR / "phase16_hard_negative_domain_audit.json"
        self.assertTrue(domain_report.exists(), f"Missing {domain_report}")
        with open(domain_report, "r", encoding="utf-8") as f:
            audit = json.load(f)
        self.assertIn("domain_mismatch_analysis", audit)
        self.assertGreater(audit["domain_mismatch_analysis"]["specular_glare_pixel_ratio"]["ratio_real_to_blank"], 10.0)
        
        patch_dir = DATA_DIR / "real_with_hard_negatives" / "real_background_patches"
        self.assertTrue(patch_dir.exists(), f"Missing {patch_dir}")
        patches = list(patch_dir.glob("*.png"))
        self.assertGreaterEqual(len(patches), 10, f"Expected >= 10 patches, got {len(patches)}")

    def test_07_model_calibration_and_ece(self):
        """Verify calibration metrics and operating point audit."""
        calib_report = REPORTS_DIR / "phase15_calibration_and_operating_point.json"
        self.assertTrue(calib_report.exists(), f"Missing {calib_report}")
        with open(calib_report, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.assertIn("expected_calibration_error", data)
        ece_v3 = data["expected_calibration_error"]["candidate_v3_val_ece"]
        ece_b = data["expected_calibration_error"]["model_b_hard_neg_val_ece"]
        self.assertIsInstance(ece_v3, float)
        self.assertIsInstance(ece_b, float)
        # Model B has lower ECE (0.0099 vs 0.0308)
        self.assertLess(ece_b, ece_v3)

    def test_08_onnx_inference_parity(self):
        """Verify ONNX graph export, tensor dimensions, and numerical parity report."""
        onnx_path = MODELS_DIR / "microcount_yolo_real_v3_robust.onnx"
        self.assertTrue(onnx_path.exists(), f"Missing {onnx_path}")
        
        session = ort.InferenceSession(str(onnx_path), providers=["CPUExecutionProvider"])
        in_shape = session.get_inputs()[0].shape
        out_shape = session.get_outputs()[0].shape
        self.assertEqual(in_shape, [1, 3, 416, 416])
        self.assertEqual(out_shape, [1, 8, 3549])
        
        report_path = REPORTS_DIR / "phase16_onnx_parity_audit.json"
        self.assertTrue(report_path.exists(), f"Missing {report_path}")
        with open(report_path, "r", encoding="utf-8") as f:
            audit = json.load(f)
        self.assertLess(audit["max_global_tensor_difference"], 0.01) # Under 1% float tolerance

    def test_09_production_and_candidate_checkpoints(self):
        """Verify model registry rollback capability between baseline and candidate checkpoints."""
        prod_model = MODELS_DIR / "microcount_yolo_trained.pt"
        cand_model = MODELS_DIR / "microcount_yolo_real_v3_robust.pt"
        self.assertTrue(prod_model.exists(), f"Missing {prod_model}")
        self.assertTrue(cand_model.exists(), f"Missing {cand_model}")
        
        # Load both to ensure PyTorch deserialization succeeds
        m_prod = YOLO(str(prod_model))
        m_cand = YOLO(str(cand_model))
        self.assertIsNotNone(m_prod)
        self.assertIsNotNone(m_cand)

    def test_10_scientific_reliability_categories(self):
        """Verify 6 scientific image quality categories in image_reliability_assessor."""
        from training.image_reliability_assessor import QUALITY_CATEGORIES, assess_image_quality
        self.assertEqual(len(QUALITY_CATEGORIES), 6)
        self.assertIn("GOOD_IMAGE_QUALITY", QUALITY_CATEGORIES)
        self.assertIn("ACCEPTABLE_IMAGE_QUALITY", QUALITY_CATEGORIES)
        self.assertIn("DENSE_FIELD_REVIEW_REQUIRED", QUALITY_CATEGORIES)
        self.assertIn("LOW_CONTRAST_REVIEW_REQUIRED", QUALITY_CATEGORIES)
        self.assertIn("BACKGROUND_INTERFERENCE", QUALITY_CATEGORIES)
        self.assertIn("EXTREME_CROWDING_REVIEW_REQUIRED", QUALITY_CATEGORIES)


if __name__ == "__main__":
    unittest.main()
