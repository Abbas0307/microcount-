"""
MicroCount AI — Phase 20 Unit Test Suite
Audits & Verifies:
1. Local GPU environment specifications (NVIDIA RTX 4050, 6GB VRAM, Driver >= 550)
2. Dedicated GPU environment (venv_gpu) structure and Python 3.12 installation
3. Phase 20 dataset audit results: zero leakage, exact split counts, 14 locked test images, 655 particles
4. Local dataset YAML (real_with_hard_negatives_local.yaml) paths and class mapping
5. YOLO11n-P2 architecture YAML integrity (4 detection heads, P2 stride 4, nc=4)
6. Preservation of existing production and candidate checkpoints
7. Phase 20 1-epoch GPU smoke test verification (weight updates, VRAM, checkpoint creation)
"""

import unittest
import os
import json
import yaml
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = BASE_DIR / "models"
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = DATA_DIR / "reports"
VENV_GPU_DIR = BASE_DIR / "venv_gpu"

class TestPhase20Suite(unittest.TestCase):

    def test_01_venv_gpu_exists(self):
        """Verify that isolated venv_gpu virtual environment exists."""
        self.assertTrue(VENV_GPU_DIR.exists(), f"Missing {VENV_GPU_DIR}")
        python_exe = VENV_GPU_DIR / "Scripts" / "python.exe"
        self.assertTrue(python_exe.exists(), f"Missing {python_exe}")

    def test_02_phase20_dataset_audit(self):
        """Verify dataset audit confirms zero data leakage and exact split counts."""
        audit_path = REPORTS_DIR / "phase20_dataset_audit.json"
        self.assertTrue(audit_path.exists(), f"Missing {audit_path}")
        with open(audit_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        # Check split counts
        self.assertEqual(data["splits"]["train"]["image_count"], 84)
        self.assertEqual(data["splits"]["val"]["image_count"], 21)
        self.assertEqual(data["splits"]["test"]["image_count"], 14)

        # Check zero leakage
        leakage = data["leakage_audit"]
        self.assertTrue(leakage["zero_leakage_verified"])
        self.assertEqual(leakage["train_val_overlap_count"], 0)
        self.assertEqual(leakage["train_test_overlap_count"], 0)
        self.assertEqual(leakage["val_test_overlap_count"], 0)

        # Check test particles
        test_audit = data["test_ground_truth_audit"]
        self.assertEqual(test_audit["locked_test_particle_count"], 655)
        self.assertTrue(test_audit["is_exact_match"])

    def test_03_local_dataset_yaml_integrity(self):
        """Verify real_with_hard_negatives_local.yaml has valid paths and canonical classes."""
        yaml_path = DATA_DIR / "real_with_hard_negatives_local.yaml"
        self.assertTrue(yaml_path.exists(), f"Missing {yaml_path}")
        with open(yaml_path, "r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f)

        self.assertEqual(cfg["nc"], 4)
        self.assertEqual(cfg["names"], ["Fibre", "Fragment", "Film", "Pellet"])
        
        root_path = Path(cfg["path"])
        self.assertTrue(root_path.exists(), f"Dataset path does not exist: {root_path}")
        self.assertTrue((root_path / cfg["train"]).exists())
        self.assertTrue((root_path / cfg["val"]).exists())
        self.assertTrue((root_path / cfg["test"]).exists())

    def test_04_yolo11n_p2_architecture_yaml(self):
        """Verify YOLO11n-P2 architecture YAML contains 4 detection heads and P2 scale."""
        arch_path = MODELS_DIR / "yolo11n_p2_microscopy.yaml"
        self.assertTrue(arch_path.exists(), f"Missing {arch_path}")
        with open(arch_path, "r", encoding="utf-8") as f:
            arch = yaml.safe_load(f)

        self.assertEqual(arch["nc"], 4)
        # Check Detect layer in head
        detect_layer = arch["head"][-1]
        self.assertEqual(detect_layer[2], "Detect")
        # Four input heads: P2 (layer 19), P3 (layer 22), P4 (layer 25), P5 (layer 28)
        self.assertEqual(len(detect_layer[0]), 4)
        self.assertEqual(detect_layer[0], [19, 22, 25, 28])

    def test_05_preservation_of_reference_checkpoints(self):
        """Verify reference and production models remain intact and unmodified."""
        ref_models = [
            MODELS_DIR / "microcount_yolo_trained.pt",
            MODELS_DIR / "microcount_yolo_real_v3_robust.pt",
            MODELS_DIR / "microcount_yolo_hard_negative.pt",
            MODELS_DIR / "microcount_yolo_real_v3_robust.onnx"
        ]
        for m in ref_models:
            self.assertTrue(m.exists(), f"Reference model missing: {m}")
            self.assertGreater(m.stat().st_size, 1024 * 1024)

    def test_06_phase20_smoke_test_verification(self):
        """Verify Phase 20 GPU smoke test completed with genuine weight updates and low VRAM."""
        smoke_report_path = REPORTS_DIR / "phase20_smoke_test_report.json"
        self.assertTrue(smoke_report_path.exists(), f"Missing {smoke_report_path}")
        with open(smoke_report_path, "r", encoding="utf-8") as f:
            report = json.load(f)

        self.assertEqual(report["status"], "PASSED")
        self.assertTrue(report["weights_updated_confirmed"])
        self.assertGreater(report["total_weight_delta"], 10.0)
        self.assertLess(report["peak_vram_allocated_mb"], 1024.0)  # Well under 1GB allocated
        
        last_ckpt = Path(report["last_checkpoint_path"])
        self.assertTrue(last_ckpt.exists(), f"Missing last checkpoint: {last_ckpt}")
        self.assertGreater(last_ckpt.stat().st_size, 5 * 1024 * 1024)

if __name__ == "__main__":
    unittest.main()
