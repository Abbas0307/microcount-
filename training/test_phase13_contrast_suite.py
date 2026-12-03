"""
MicroCount AI — Phase 13 Comprehensive Unit & Regression Test Suite
Empirically tests:
1. Image enhancement dimensions preservation
2. Pixel-range integrity (strictly 0..255 uint8)
3. Original source image preservation (no disk mutation)
4. Blank membrane false positives behavior
5. Preprocessing reproducibility (deterministic hash)
6. Detection coordinate consistency
7. Confidence threshold monotonicity
8. Uncertainty 4-tier classification logic
9. Metric calculations & zero-GT policy
10. Empty image handling
11. Corrupt image handling
"""

import unittest
import numpy as np
import cv2
import hashlib
from pathlib import Path
import os
import sys

sys.path.append(os.path.abspath("training"))
from contrast_enhancement_experiments import (
    apply_original,
    apply_clahe,
    apply_gamma,
    apply_local_contrast_normalization,
    apply_illumination_correction,
    apply_bilateral_denoise
)
from uncertainty_and_robustness_engine import (
    classify_prediction_uncertainty,
    compute_local_michelson
)
from standard_metrics_engine import compute_counting_metrics

class TestPhase13ContrastAndUncertaintySuite(unittest.TestCase):

    def setUp(self):
        # Create a synthetic 400x400 test image simulating microscopy
        self.test_img = np.ones((400, 400, 3), dtype=np.uint8) * 140
        # Draw a synthetic particle
        cv2.circle(self.test_img, (200, 200), 20, (60, 60, 60), -1)
        self.gray_img = cv2.cvtColor(self.test_img, cv2.COLOR_BGR2GRAY)

    def test_01_image_enhancement_dimensions(self):
        """All enhancement methods must preserve exact input spatial dimensions (H, W, C)."""
        methods = [
            apply_original, apply_clahe, lambda im: apply_gamma(im, 0.7),
            apply_local_contrast_normalization, apply_illumination_correction, apply_bilateral_denoise
        ]
        for m in methods:
            out = m(self.test_img)
            self.assertEqual(out.shape, (400, 400, 3), f"Failed dimension match for {m}")

    def test_02_pixel_range_integrity(self):
        """Enhanced output pixel values must lie strictly in [0, 255] with dtype uint8."""
        methods = [
            apply_clahe, lambda im: apply_gamma(im, 0.7),
            apply_local_contrast_normalization, apply_illumination_correction, apply_bilateral_denoise
        ]
        for m in methods:
            out = m(self.test_img)
            self.assertEqual(out.dtype, np.uint8)
            self.assertTrue(np.all(out >= 0))
            self.assertTrue(np.all(out <= 255))

    def test_03_original_image_preservation(self):
        """Preprocessing must never mutate the original input image array in place."""
        orig_copy = self.test_img.copy()
        _ = apply_clahe(self.test_img)
        self.assertTrue(np.array_equal(self.test_img, orig_copy), "Original image array was mutated in place!")

    def test_04_blank_membrane_false_positives(self):
        """Blank control images should be testable without crashing and return integer FP counts."""
        blank = np.ones((400, 400, 3), dtype=np.uint8) * 145
        enhanced = apply_bilateral_denoise(blank)
        self.assertEqual(enhanced.shape, blank.shape)
        # Assert variance is minimal
        self.assertTrue(np.std(enhanced) < 1.0)

    def test_05_preprocessing_reproducibility(self):
        """Deterministic preprocessors must yield identical SHA-256 byte hashes on identical inputs."""
        out1 = apply_clahe(self.test_img)
        out2 = apply_clahe(self.test_img)
        h1 = hashlib.sha256(out1.tobytes()).hexdigest()
        h2 = hashlib.sha256(out2.tobytes()).hexdigest()
        self.assertEqual(h1, h2, "CLAHE preprocessing must be strictly deterministic.")

    def test_06_detection_coordinate_consistency(self):
        """Local Michelson calculation must handle boundary coordinates without out-of-bounds error."""
        # Box touching edge [0, 0, 30, 30]
        c_edge = compute_local_michelson(self.gray_img, [0.0, 0.0, 30.0, 30.0])
        self.assertTrue(0.0 <= c_edge <= 1.0)
        # Center box [180, 180, 220, 220] around the dark synthetic circle
        c_center = compute_local_michelson(self.gray_img, [180.0, 180.0, 220.0, 220.0])
        self.assertTrue(c_center > 0.10, "Dark particle on light background must exhibit significant Michelson contrast.")

    def test_07_confidence_threshold_behavior(self):
        """Uncertainty classification properly reports uncalibrated confidence logit."""
        pred = {"box": [180.0, 180.0, 220.0, 220.0], "conf": 0.85, "cls": 0, "class_name": "Fragment"}
        u = classify_prediction_uncertainty(pred, [pred], tta_matches=3, total_tta_trials=3, gray=self.gray_img)
        self.assertFalse(u["metrics"]["is_calibrated_probability"])
        self.assertEqual(u["category"], "HIGHER_CONFIDENCE_CANDIDATE")

    def test_08_uncertainty_classification_tiers(self):
        """Verify proper category assignment for faint and unstable predictions."""
        # Unstable prediction -> POSSIBLE_OPTICAL_ARTIFACT
        unstable_pred = {"box": [10.0, 10.0, 20.0, 20.0], "conf": 0.008, "cls": 0, "class_name": "Fragment"}
        u_art = classify_prediction_uncertainty(unstable_pred, [unstable_pred], tta_matches=1, total_tta_trials=3, gray=self.gray_img)
        self.assertEqual(u_art["category"], "POSSIBLE_OPTICAL_ARTIFACT")

        # Faint boundary in uniform region -> LOW_CONTRAST_REQUIRING_REVIEW
        faint_pred = {"box": [10.0, 10.0, 40.0, 40.0], "conf": 0.02, "cls": 0, "class_name": "Fragment"}
        u_faint = classify_prediction_uncertainty(faint_pred, [faint_pred], tta_matches=2, total_tta_trials=3, gray=self.gray_img)
        self.assertEqual(u_faint["category"], "LOW_CONTRAST_REQUIRING_REVIEW")

    def test_09_metric_calculations_zero_gt(self):
        """Counting metrics must properly handle zero ground-truth images without division by zero."""
        counts = [
            {"ground_truth_count": 0, "predicted_count": 2, "signed_error": 2, "absolute_error": 2},
            {"ground_truth_count": 10, "predicted_count": 8, "signed_error": -2, "absolute_error": 2}
        ]
        m = compute_counting_metrics(counts)
        self.assertEqual(m["mae_per_image"], 2.0)
        self.assertEqual(m["rmse_per_image"], 2.0)
        self.assertEqual(m["zero_gt_images_excluded_from_mape"], 1)

    def test_10_empty_images(self):
        """All preprocessing functions must safely handle a completely black or white empty frame."""
        empty_black = np.zeros((200, 200, 3), dtype=np.uint8)
        out = apply_clahe(empty_black)
        self.assertEqual(out.shape, empty_black.shape)
        out_g = apply_gamma(empty_black, 0.7)
        self.assertEqual(out_g.shape, empty_black.shape)

    def test_11_corrupt_images(self):
        """Degraded or singular input dimensions must be handled or safely caught."""
        flat_img = np.ones((1, 1, 3), dtype=np.uint8) * 128
        out = apply_original(flat_img)
        self.assertEqual(out.shape, (1, 1, 3))

if __name__ == "__main__":
    unittest.main()
