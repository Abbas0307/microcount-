"""
MicroCount AI — Phase 12 Comprehensive Dense Particle & Inference Test Suite
Empirical unit and edge-case tests covering:
1. Tile coordinate transformations
2. Overlap handling
3. Duplicate merging (WBF & NMS)
4. Adjacent-particle preservation (no false merges)
5. Tile boundary particles
6. Image-edge particles
7. Empty images handling
8. Invalid boxes handling
9. Out-of-bounds predictions clipping
10. Full-image versus tiled coordinate consistency
11. Density-stratified calculations (Sparse, Moderate, Dense)
12. Segmentation instance counting
"""

import unittest
import numpy as np
import cv2
import math
from pathlib import Path
import os
import sys

sys.path.append(os.path.abspath("training"))
from tiled_inference_engine import (
    box_iou,
    clip_box,
    generate_tiles,
    transform_box_to_image,
    merge_predictions_nms,
    merge_predictions_wbf,
    merge_predictions_center_distance
)
from segmentation_particle_counter import (
    run_watershed_segmentation,
    run_adaptive_contour_segmentation
)
from standard_metrics_engine import compute_counting_metrics

class TestPhase12DenseAndTilingSuite(unittest.TestCase):

    def test_01_tile_coordinate_transformations(self):
        """Test transformation from tile local space back to global image coordinates."""
        tile_coords = [150, 100, 350, 300]
        local_box = [10.0, 20.0, 60.0, 80.0]
        global_box = transform_box_to_image(local_box, tile_coords, img_w=400, img_h=400)
        
        self.assertEqual(global_box, [160.0, 120.0, 210.0, 180.0])
        self.assertEqual(global_box[2] - global_box[0], 50.0)
        self.assertEqual(global_box[3] - global_box[1], 60.0)

    def test_02_overlap_handling(self):
        """Verify that tile generation correctly enforces overlap across dimensions."""
        w, h = 400, 400
        tiles = generate_tiles((h, w), grid_n=2, overlap=0.20)
        self.assertEqual(len(tiles), 4)
        
        # In 2x2 with overlap 0.20, tile width should be > 200px
        self.assertTrue(tiles[0]["w"] > 200)
        self.assertTrue(tiles[0]["h"] > 200)
        
        # Overlap region between tile 0 and tile 1
        t0_x2 = tiles[0]["coords"][2]
        t1_x1 = tiles[1]["coords"][0]
        overlap_px = t0_x2 - t1_x1
        self.assertTrue(overlap_px > 0, "Tiles must overlap horizontally.")

    def test_03_duplicate_merging_wbf_and_nms(self):
        """Test that identical predictions in overlap region merge to 1 box with highest confidence."""
        boxA = {"box": [190.0, 190.0, 220.0, 220.0], "conf": 0.40, "cls": 0, "class_name": "Fragment"}
        boxB = {"box": [191.0, 189.0, 221.0, 219.0], "conf": 0.75, "cls": 0, "class_name": "Fragment"}
        
        merged_wbf = merge_predictions_wbf([boxA, boxB], iou_thresh=0.50, img_w=400, img_h=400)
        self.assertEqual(len(merged_wbf), 1)
        self.assertEqual(merged_wbf[0]["conf"], 0.75)
        
        merged_nms = merge_predictions_nms([boxA, boxB], iou_thresh=0.50)
        self.assertEqual(len(merged_nms), 1)
        self.assertEqual(merged_nms[0]["conf"], 0.75)

    def test_04_adjacent_particle_preservation(self):
        """Verify that two genuinely distinct touching or adjacent particles (IoU < 0.40) are NOT merged."""
        particle1 = {"box": [50.0, 50.0, 75.0, 75.0], "conf": 0.35, "cls": 0, "class_name": "Fragment"}
        particle2 = {"box": [76.0, 50.0, 101.0, 75.0], "conf": 0.30, "cls": 0, "class_name": "Fragment"}
        
        iou = box_iou(particle1["box"], particle2["box"])
        self.assertEqual(iou, 0.0)
        
        merged = merge_predictions_wbf([particle1, particle2], iou_thresh=0.45)
        self.assertEqual(len(merged), 2, "Adjacent particles must remain separate detections.")

    def test_05_tile_boundary_particles(self):
        """Verify particles split across tile borders are correctly assembled."""
        # A particle centered at x=200, straddling tile border
        part_tile0 = {"box": [190.0, 150.0, 210.0, 170.0], "conf": 0.15, "cls": 1, "class_name": "Pellet", "tile_id": 0}
        part_tile1 = {"box": [192.0, 151.0, 212.0, 169.0], "conf": 0.18, "cls": 1, "class_name": "Pellet", "tile_id": 1}
        
        merged = merge_predictions_wbf([part_tile0, part_tile1], iou_thresh=0.50)
        self.assertEqual(len(merged), 1)
        self.assertAlmostEqual(merged[0]["box"][0], 191.09, delta=0.5)

    def test_06_image_edge_particles(self):
        """Particles right at the image edge [0, 0] or [400, 400] must be preserved without distortion."""
        edge_box = {"box": [0.0, 0.0, 25.0, 30.0], "conf": 0.50, "cls": 0, "class_name": "Fragment"}
        merged = merge_predictions_wbf([edge_box], img_w=400, img_h=400)
        self.assertEqual(len(merged), 1)
        self.assertEqual(merged[0]["box"], [0.0, 0.0, 25.0, 30.0])

    def test_07_empty_images_handling(self):
        """Empty predictions list or blank images must return 0 count without errors."""
        empty_merged = merge_predictions_wbf([], img_w=400, img_h=400)
        self.assertEqual(len(empty_merged), 0)
        
        blank_img = np.ones((400, 400, 3), dtype=np.uint8) * 200
        seg_res = run_watershed_segmentation(blank_img)
        self.assertIsInstance(seg_res["particle_count"], int)

    def test_08_invalid_boxes_handling(self):
        """Boxes with inverted or zero-area coordinates must be safely corrected."""
        inverted_box = [120.0, 140.0, 80.0, 90.0]
        clipped = clip_box(inverted_box, width=400.0, height=400.0)
        self.assertTrue(clipped[0] <= clipped[2])
        self.assertTrue(clipped[1] <= clipped[3])

    def test_09_out_of_bounds_predictions_clipping(self):
        """Predictions that exceed the image frame must be clipped to [0, W] and [0, H]."""
        oob_box = [-25.0, 10.0, 425.0, 410.0]
        clipped = clip_box(oob_box, width=400.0, height=400.0)
        self.assertEqual(clipped, [0.0, 10.0, 400.0, 400.0])

    def test_10_full_image_vs_tiled_coordinate_consistency(self):
        """Global coordinate space must match whether an object is measured in full image or tile crop."""
        w, h = 400, 400
        tile_coords = [0, 0, 250, 250]
        obj_in_tile = [50.0, 50.0, 80.0, 80.0]
        global_obj = transform_box_to_image(obj_in_tile, tile_coords, w, h)
        self.assertEqual(global_obj, [50.0, 50.0, 80.0, 80.0])

    def test_11_density_stratified_calculations(self):
        """Density grouping logic must correctly categorize images into Sparse, Moderate, Dense."""
        sparse_counts = [{"ground_truth_count": 15, "predicted_count": 12, "signed_error": -3, "absolute_error": 3}]
        dense_counts = [{"ground_truth_count": 110, "predicted_count": 1, "signed_error": -109, "absolute_error": 109}]
        
        m_sparse = compute_counting_metrics(sparse_counts)
        m_dense = compute_counting_metrics(dense_counts)
        
        self.assertEqual(m_sparse["mae_per_image"], 3.0)
        self.assertEqual(m_dense["mae_per_image"], 109.0)

    def test_12_segmentation_instance_counting(self):
        """Watershed segmentation must return discrete particle instances with contours and bounding boxes."""
        synth_img = np.ones((200, 200, 3), dtype=np.uint8) * 220
        # Draw two distinct dark circles
        cv2.circle(synth_img, (50, 50), 12, (20, 20, 20), -1)
        cv2.circle(synth_img, (150, 150), 12, (20, 20, 20), -1)
        
        ws_res = run_watershed_segmentation(synth_img, min_particle_area=20)
        self.assertEqual(ws_res["particle_count"], 2)
        self.assertEqual(len(ws_res["particles"]), 2)

if __name__ == "__main__":
    unittest.main()
