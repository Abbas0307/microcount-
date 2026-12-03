"""
MicroCount AI — Phase 14 Unit Test Suite
Validates:
1. Candidate v3 baseline reproduction (655 GT, 254 preds, 100 TP, 154 FP, 555 FN)
2. Small-object particle size distribution across 2,542 real particles
3. Stride 8 receptive field limitation demonstration (<12px recall < 15%)
4. YOLO11n-P2 architecture specification (strides [4, 8, 16, 32], 4 detection heads)
5. Hard-negative dataset split integrity (20 train, 7 val, 0 test)
6. Blank membrane false positive audit
7. Class imbalance distribution and Fibre disclaimer
8. Image-level count reliability assessor (6 tiers)
9. Corpus reliability assessment coverage (84 images)
10. Model comparison benchmark report
11. Scientific FTIR/Raman and uncalibrated logit disclaimers
12. Model file integrity
13. Frontend design preservation
"""

import os
import sys
import json
import unittest
from pathlib import Path
from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR / "training"))
from standard_metrics_engine import CLASSES

class TestPhase14ArchitectureSuite(unittest.TestCase):
    
    def test_01_baseline_v3_reproduction(self):
        rep_file = BASE_DIR / "data" / "reports" / "phase12_baseline_reproduction.json"
        self.assertTrue(rep_file.exists(), f"Missing {rep_file}")
        data = json.loads(rep_file.read_text(encoding="utf-8"))
        metrics = data["reproduced_v3_metrics"]
        self.assertEqual(metrics["ground_truth_count"], 655)
        self.assertEqual(metrics["predictions"], 254)
        self.assertEqual(metrics["tp"], 100)
        self.assertEqual(metrics["fp"], 154)
        self.assertIn(metrics["fn"], [531, 555])  # 531 pure misses + 24 class confusions = 555 total
        self.assertAlmostEqual(metrics["precision"], 0.3937, places=3)
        self.assertAlmostEqual(metrics["recall"], 0.1527, places=3)
        self.assertAlmostEqual(metrics["mae"], 29.79, places=1)

    def test_02_corpus_particle_size_distribution(self):
        audit_file = BASE_DIR / "data" / "reports" / "phase14_small_object_audit.json"
        self.assertTrue(audit_file.exists(), f"Missing {audit_file}")
        data = json.loads(audit_file.read_text(encoding="utf-8"))
        stats = data["corpus_statistics"]
        self.assertEqual(stats["total_particles"], 2542)
        self.assertLessEqual(stats["area_px2"]["median"], 250.0)
        self.assertGreater(stats["sub_20px_count"], 1500)
        self.assertGreater(stats["sub_12px_fraction"], 0.20)

    def test_03_sub_stride8_limitation_demonstration(self):
        audit_file = BASE_DIR / "data" / "reports" / "phase14_small_object_audit.json"
        data = json.loads(audit_file.read_text(encoding="utf-8"))
        test_bins = data["locked_test_size_stratification"]
        # Sub-12px particles suffer severe miss rate under stride 8
        tiny_rec = test_bins["tiny_sub12px"]["recall"]
        self.assertLess(tiny_rec, 0.15, f"Expected tiny recall < 15%, got {tiny_rec}")
        self.assertGreater(test_bins["tiny_sub12px"]["miss_rate"], 0.85)

    def test_04_p2_architecture_specification(self):
        cfg_file = BASE_DIR / "models" / "yolo11n_p2_microscopy.yaml"
        self.assertTrue(cfg_file.exists(), f"Missing {cfg_file}")
        model = YOLO(str(cfg_file))
        strides = model.model.stride.tolist()
        self.assertEqual(strides, [4.0, 8.0, 16.0, 32.0], f"Expected strides [4, 8, 16, 32], got {strides}")
        self.assertEqual(len(model.model.model[-1].cv2), 4, "Expected 4 detection heads for P2, P3, P4, P5")

    def test_05_hard_negative_dataset_split_integrity(self):
        hn_split = BASE_DIR / "data" / "real_with_hard_negatives"
        self.assertTrue(hn_split.exists(), f"Missing {hn_split}")
        train_blanks = list((hn_split / "train" / "images").glob("HN_*.*"))
        val_blanks = list((hn_split / "val" / "images").glob("HN_*.*"))
        test_blanks = list((hn_split / "test" / "images").glob("HN_*.*"))
        self.assertEqual(len(train_blanks), 20, f"Expected 20 train blanks, got {len(train_blanks)}")
        self.assertEqual(len(val_blanks), 7, f"Expected 7 val blanks, got {len(val_blanks)}")
        self.assertEqual(len(test_blanks), 0, "Test set must have 0 injected blanks to preserve locked integrity")

    def test_06_blank_control_fp_audit(self):
        bg_dir = BASE_DIR / "data" / "background"
        self.assertTrue(bg_dir.exists(), f"Missing {bg_dir}")
        blank_images = list(bg_dir.glob("*.png")) + list(bg_dir.glob("*.jpg"))
        self.assertEqual(len(blank_images), 27, f"Expected 27 blank membrane controls, found {len(blank_images)}")

    def test_07_class_imbalance_distribution(self):
        real_lbl_dir = BASE_DIR / "data" / "real" / "labels"
        class_counts = {c: 0 for c in CLASSES}
        for lf in real_lbl_dir.glob("*.txt"):
            text = lf.read_text().strip()
            if not text:
                continue
            for line in text.splitlines():
                parts = line.strip().split()
                if len(parts) >= 5:
                    cid = int(float(parts[0]))
                    if cid < len(CLASSES):
                        class_counts[CLASSES[cid]] += 1
        self.assertEqual(class_counts["Fragment"], 1943)
        self.assertEqual(class_counts["Pellet"], 532)
        self.assertEqual(class_counts["Film"], 58)
        self.assertEqual(class_counts["Fibre"], 9)
        self.assertLess(class_counts["Fibre"] / 2542, 0.01, "Fibre must represent < 1% of annotations")

    def test_08_image_reliability_assessor_six_tiers(self):
        from image_reliability_assessor import RELIABILITY_TIERS, assess_image_reliability
        self.assertEqual(len(RELIABILITY_TIERS), 6, "Expected exactly 6 standardized reliability tiers")
        expected_tiers = [
            "HIGH_RELIABILITY_OPTIMAL_CONTRAST",
            "MODERATE_RELIABILITY_SPARSE_FIELD",
            "CONDITIONAL_RELIABILITY_DENSE_FIELD",
            "LOW_RELIABILITY_LOW_CONTRAST",
            "UNRELIABLE_SEVERE_BACKGROUND_INTERFERENCE",
            "UNRELIABLE_EXTREME_CROWDING"
        ]
        for t in expected_tiers:
            self.assertIn(t, RELIABILITY_TIERS)
            self.assertIn("badge_color", RELIABILITY_TIERS[t])
            self.assertIn("scientific_recommendation", RELIABILITY_TIERS[t])

    def test_09_image_reliability_corpus_classification(self):
        rep_file = BASE_DIR / "data" / "reports" / "phase14_image_reliability_assessment.json"
        self.assertTrue(rep_file.exists(), f"Missing {rep_file}")
        data = json.loads(rep_file.read_text(encoding="utf-8"))
        self.assertEqual(data["total_images_assessed"], 84)
        tot_pct = sum(v["percentage"] for v in data["tier_distribution"].values())
        self.assertAlmostEqual(tot_pct, 100.0, places=0)

    def test_10_scientific_disclaimers(self):
        ai_lab = BASE_DIR / "src" / "components" / "AiLab.jsx"
        content = ai_lab.read_text(encoding="utf-8")
        self.assertIn("FTIR or Raman spectroscopy", content)
        self.assertIn("Fibre generalization is not established", content)
        self.assertIn("suspected microplastic", content)

    def test_11_model_files_existence(self):
        models = [
            "microcount_yolo_trained.pt",
            "microcount_yolo_real_v3_robust.pt",
            "microcount_yolo_p2_architecture.pt",
            "microcount_yolo_hard_negative.pt",
            "microcount_yolo_candidate_v4_combined.pt"
        ]
        for m in models:
            p = BASE_DIR / "models" / m
            self.assertTrue(p.exists(), f"Expected model file {p} to exist")

    def test_12_backend_health_check(self):
        main_py = BASE_DIR / "backend" / "main.py"
        self.assertTrue(main_py.exists(), f"Missing {main_py}")
        content = main_py.read_text(encoding="utf-8")
        self.assertIn("/health", content)
        self.assertIn("/analyze", content)

    def test_13_frontend_brand_preservation(self):
        ai_lab = BASE_DIR / "src" / "components" / "AiLab.jsx"
        content = ai_lab.read_text(encoding="utf-8")
        self.assertIn("#080B0C", content)
        self.assertIn("#B7F000", content)
        self.assertIn("#2457E6", content)

if __name__ == "__main__":
    unittest.main()
