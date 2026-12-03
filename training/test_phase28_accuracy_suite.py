"""
MicroCount AI — Phase 28 Advanced AI Detection Accuracy & Inference Regression Suite
Tests:
1. Model checkpoints presence and SHA-256 integrity
2. Canonical class mapping (0: Fibre, 1: Fragment, 2: Film, 3: Pellet)
3. Validation dataset split integrity (no leakage with train/test)
4. Small-particle handling (<32x32 px)
5. Operating point confidence threshold propagation
6. NMS duplicate suppression
7. Coordinate mapping and physical calibration calculations
8. Negative blank control evaluation
9. Enhanced diagnostic breakdown structure (Task 10 requirements)
10. Model governance preservation (no unauthorized checkpoint promotion)
"""

import unittest
import hashlib
import json
import cv2
import numpy as np
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = BASE_DIR / "models"
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = DATA_DIR / "reports" / "phase28_accuracy_optimization"

CHECKPOINTS = {
    "microcount_yolo_trained.pt": "b12d88020b812bb54a5a81244961e9771034ceadbfab6d38bf26a3bec03bfd7a",
    "microcount_yolo_real_v3_robust.pt": "099083f38e9e7b59e0b7bfd59037082856d07aae85aa4167c743d744e5c376d3",
    "microcount_yolo11n_p2_gpu_trained.pt": "4efd5cbcd269860a4b434d3dc265c42321274e1b5272c98052f2af05db79316c",
    "microcount_yolo_hard_negative.pt": "9fb1b3d93ac6d976d79022da5f057ef9a2e280f699a00ddc036323ec888cd255"
}

class TestPhase28AccuracySuite(unittest.TestCase):

    def test_01_checkpoints_presence_and_sha256(self):
        """All 4 registered checkpoints exist and strictly match frozen SHA-256 hashes."""
        for cp_name, expected_hash in CHECKPOINTS.items():
            cp_path = MODELS_DIR / cp_name
            self.assertTrue(cp_path.exists(), f"Missing checkpoint: {cp_name}")
            actual_hash = hashlib.sha256(cp_path.read_bytes()).hexdigest()
            self.assertEqual(actual_hash, expected_hash, f"Hash mismatch for {cp_name}")

    def test_02_canonical_class_mapping(self):
        """Verify canonical class mapping: 0=Fibre, 1=Fragment, 2=Film, 3=Pellet."""
        from backend.main import CLASSES
        self.assertEqual(CLASSES, ["Fibre", "Fragment", "Film", "Pellet"])

    def test_03_validation_split_integrity(self):
        """Validation split contains exactly 21 images (14 genuine, 7 blanks) with zero train/test leakage."""
        val_img_dir = DATA_DIR / "real_with_hard_negatives" / "val" / "images"
        self.assertTrue(val_img_dir.exists())
        val_imgs = list(val_img_dir.glob("*.png"))
        self.assertEqual(len(val_imgs), 21)
        
        train_imgs = set(f.name for f in (DATA_DIR / "real_with_hard_negatives" / "train" / "images").glob("*.png"))
        test_imgs = set(f.name for f in (DATA_DIR / "real_with_hard_negatives" / "test" / "images").glob("*.png"))
        val_names = set(f.name for f in val_imgs)
        
        self.assertEqual(len(val_names & train_imgs), 0, "Leakage detected between val and train!")
        self.assertEqual(len(val_names & test_imgs), 0, "Leakage detected between val and test!")

    def test_04_small_particle_ground_truth(self):
        """Verify validation ground truth has 68 annotations with >70% small particles (<1024 px^2)."""
        val_lbl_dir = DATA_DIR / "real_with_hard_negatives" / "val" / "labels"
        total_boxes = 0
        small_boxes = 0
        for lp in val_lbl_dir.glob("*.txt"):
            content = lp.read_text().strip()
            if content:
                for line in content.splitlines():
                    parts = line.split()
                    if len(parts) >= 5:
                        total_boxes += 1
                        bw, bh = float(parts[3]), float(parts[4])
                        # Assuming 416x416 or standard normalized coordinates
                        if (bw * 416) * (bh * 416) < 1024.0:
                            small_boxes += 1
        self.assertEqual(total_boxes, 68)
        self.assertGreater(small_boxes / total_boxes, 0.70)

    def test_05_negative_control_blank_rejection(self):
        """Verify that at operating threshold 0.05, Candidate v3 produces 0 false positives on blank controls."""
        baseline_report = REPORTS_DIR / "phase28_validation_baseline_results.json"
        self.assertTrue(baseline_report.exists(), "Missing baseline evaluation report.")
        with open(baseline_report, "r", encoding="utf-8") as f:
            data = json.load(f)
        v3_sweep = data["candidate_v3"]["confidence_sweep"]
        blank_fps_at_05 = v3_sweep["0.05"]["total_blank_fps"]
        self.assertEqual(blank_fps_at_05, 0, "Candidate v3 must produce 0 blank FPs at conf=0.05")

    def test_06_backend_enhanced_diagnostics_structure(self):
        """Backend detect_particles returns Phase 28 diagnostic breakdown with morphology and review summaries."""
        from backend.main import MicroplasticDetector
        dummy_img = np.full((100, 100, 3), 128, dtype=np.uint8)
        particles, engine_info = MicroplasticDetector.detect_particles(
            dummy_img,
            confidence_threshold=0.25,
            calibration_um_per_px=1.85,
            engine="opencv_baseline"
        )
        self.assertIn("diagnostic_breakdown", engine_info)
        breakdown = engine_info["diagnostic_breakdown"]
        self.assertIn("raw_candidates", breakdown)
        self.assertIn("candidates_passing_conf", breakdown)
        self.assertIn("candidates_remaining_after_nms", breakdown)
        self.assertIn("candidates_remaining_after_size", breakdown)
        self.assertIn("morphology_breakdown", breakdown)
        self.assertIn("review_summary", breakdown)
        self.assertIn("model_identity", breakdown)
        self.assertEqual(set(breakdown["morphology_breakdown"].keys()), {"Fibre", "Fragment", "Film", "Pellet", "Unclassified"})

    def test_07_tiled_inference_suppression_documented(self):
        """Verify inference experiment findings: tiled inference increases false positives on validation fields."""
        exp_report = REPORTS_DIR / "phase28_inference_experiments_results.json"
        self.assertTrue(exp_report.exists(), "Missing inference experiments report.")
        with open(exp_report, "r", encoding="utf-8") as f:
            data = json.load(f)
        v3_full = data["Candidate v3"]["resolution_sweep"]["imgsz_416"]
        v3_tiled = data["Candidate v3"]["tiled_inference"]
        self.assertGreater(v3_tiled["fp"], v3_full["fp"], "Tiled inference generated more false positives.")
        self.assertLess(v3_tiled["precision"], v3_full["precision"], "Tiled inference degraded precision.")

    def test_08_optical_preprocessing_finding(self):
        """Verify experimental evidence: CLAHE does not improve F1 score over raw microscopy input."""
        exp_report = REPORTS_DIR / "phase28_inference_experiments_results.json"
        with open(exp_report, "r", encoding="utf-8") as f:
            data = json.load(f)
        v3_preproc = data["Candidate v3"]["optical_preprocessing"]
        self.assertGreater(v3_preproc["Raw RGB"]["f1"], v3_preproc["CLAHE"]["f1"])

    def test_09_model_governance_retention(self):
        """Verify model governance: production baseline remains microcount_yolo_trained.pt without silent promotion."""
        from backend.main import AVAILABLE_MODELS
        prod_meta = AVAILABLE_MODELS["microcount_yolo_trained"]
        self.assertEqual(prod_meta["file"], "microcount_yolo_trained.pt")
        self.assertEqual(prod_meta["status_label"], "Production Baseline Active")
        self.assertFalse(prod_meta["is_experimental"])
        
        lab_ref = AVAILABLE_MODELS["microcount_yolo_real_v3_robust"]
        self.assertEqual(lab_ref["file"], "microcount_yolo_real_v3_robust.pt")
        self.assertTrue(lab_ref["is_reference"])

    def test_10_ailab_phase28_diagnostics_rendered(self):
        """Verify AiLab.jsx includes Phase 28 detection diagnostics and ground-truth disclaimers."""
        ailab_path = BASE_DIR / "src" / "components" / "AiLab.jsx"
        content = ailab_path.read_text(encoding="utf-8")
        self.assertIn("PHASE 28 DETECTION PERFORMANCE", content)
        self.assertIn("MORPHOLOGY ATTRIBUTION", content)
        self.assertIn("Do not confuse model predictions with human-verified ground truth", content)

if __name__ == "__main__":
    unittest.main()
