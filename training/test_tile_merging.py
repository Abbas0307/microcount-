"""
Unit tests for Task 4: Tile merging, duplicate suppression, and adjacent particle preservation.
Tests:
1. One particle appearing in two overlapping tiles (deduplicated)
2. Two distinct adjacent particles (both preserved!)
3. Particles crossing tile boundaries (properly transformed & merged)
4. Duplicate predictions with different confidence scores (higher conf retained)
5. Different morphology classes (class separation preserved)
6. Multiple overlapping predictions (fused/suppressed without exploding)
7. Coordinate bounds clipping (all boxes within [0, W] and [0, H])
"""

import unittest
import numpy as np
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

class TestTileMergingAndDuplicateControl(unittest.TestCase):

    def test_coordinate_clipping(self):
        """All coordinates must remain strictly within original image bounds [0, W] and [0, H]."""
        box_out_of_bounds = [-15.0, -20.0, 450.0, 500.0]
        clipped = clip_box(box_out_of_bounds, width=400.0, height=400.0)
        self.assertEqual(clipped, [0.0, 0.0, 400.0, 400.0])
        
        # Test inverted coordinates
        box_inverted = [100.0, 150.0, 50.0, 80.0]
        clipped_inv = clip_box(box_inverted, width=400.0, height=400.0)
        self.assertTrue(clipped_inv[0] <= clipped_inv[2])
        self.assertTrue(clipped_inv[1] <= clipped_inv[3])

    def test_tile_generation_coverage(self):
        """NxN tile generation must cover the entire image with the specified overlap."""
        w, h = 400, 400
        tiles_2x2 = generate_tiles((h, w), grid_n=2, overlap=0.20)
        self.assertEqual(len(tiles_2x2), 4)
        
        # Check boundary tiles
        self.assertEqual(tiles_2x2[0]["coords"][0], 0) # Top-left x1
        self.assertEqual(tiles_2x2[0]["coords"][1], 0) # Top-left y1
        self.assertEqual(tiles_2x2[3]["coords"][2], w) # Bottom-right x2
        self.assertEqual(tiles_2x2[3]["coords"][3], h) # Bottom-right y2

    def test_one_particle_appearing_in_two_overlapping_tiles(self):
        """One particle in overlap region detected in Tile 0 and Tile 1 should merge into a single detection."""
        # Particle located at global coords [180, 50, 210, 80]
        pred_tile0 = {
            "box": [179.0, 51.0, 211.0, 79.0],
            "conf": 0.08,
            "cls": 0,
            "class_name": "Fragment",
            "tile_id": 0
        }
        pred_tile1 = {
            "box": [181.0, 49.0, 209.0, 81.0],
            "conf": 0.12,
            "cls": 0,
            "class_name": "Fragment",
            "tile_id": 1
        }
        
        # WBF Merge
        wbf_merged = merge_predictions_wbf([pred_tile0, pred_tile1], iou_thresh=0.50, img_w=400, img_h=400)
        self.assertEqual(len(wbf_merged), 1, "Duplicate particle across tiles must merge into 1 box.")
        self.assertEqual(wbf_merged[0]["conf"], 0.12, "Maximum confidence should be retained.")
        
        # NMS Merge
        nms_merged = merge_predictions_nms([pred_tile0, pred_tile1], iou_thresh=0.50, class_agnostic=True)
        self.assertEqual(len(nms_merged), 1, "NMS must suppress duplicate particle.")
        self.assertEqual(nms_merged[0]["conf"], 0.12)

    def test_two_distinct_adjacent_particles_preserved(self):
        """Two genuinely distinct adjacent particles (low IoU) must NOT be merged into one."""
        # Particle A: [100, 100, 120, 120] (area 400)
        # Particle B: [122, 100, 142, 120] (area 400, 2px gap, IoU = 0.0)
        partA = {"box": [100.0, 100.0, 120.0, 120.0], "conf": 0.25, "cls": 0, "class_name": "Fragment"}
        partB = {"box": [122.0, 100.0, 142.0, 120.0], "conf": 0.22, "cls": 0, "class_name": "Fragment"}
        
        iou = box_iou(partA["box"], partB["box"])
        self.assertEqual(iou, 0.0)
        
        wbf_res = merge_predictions_wbf([partA, partB], iou_thresh=0.45)
        self.assertEqual(len(wbf_res), 2, "Distinct adjacent particles must both be preserved.")
        
        nms_res = merge_predictions_nms([partA, partB], iou_thresh=0.45)
        self.assertEqual(len(nms_res), 2, "NMS must not suppress adjacent particle.")

    def test_touching_particles_low_iou_preserved(self):
        """Touching particles with slight boundary overlap (IoU = 0.10) must not be collapsed."""
        # Box A: [50, 50, 70, 70]
        # Box B: [68, 50, 88, 70] -> overlap of 2px width x 20px height = 40px, union = 760, IoU = 0.052
        partA = {"box": [50.0, 50.0, 70.0, 70.0], "conf": 0.15, "cls": 0, "class_name": "Fragment"}
        partB = {"box": [68.0, 50.0, 88.0, 70.0], "conf": 0.18, "cls": 0, "class_name": "Fragment"}
        
        wbf_res = merge_predictions_wbf([partA, partB], iou_thresh=0.45)
        self.assertEqual(len(wbf_res), 2, "Touching particles with IoU < 0.45 must remain 2 separate particles.")

    def test_duplicate_predictions_different_confidence(self):
        """When the same particle is predicted with different confidence, high confidence is prioritized."""
        pred_low = {"box": [200.0, 200.0, 230.0, 230.0], "conf": 0.006, "cls": 1, "class_name": "Pellet"}
        pred_high = {"box": [201.0, 199.0, 231.0, 229.0], "conf": 0.850, "cls": 1, "class_name": "Pellet"}
        
        merged = merge_predictions_wbf([pred_low, pred_high], iou_thresh=0.50)
        self.assertEqual(len(merged), 1)
        self.assertEqual(merged[0]["conf"], 0.850)

    def test_different_morphology_classes(self):
        """Predictions of different classes at the same location must not be merged into one class under class-aware merge."""
        pred_fragment = {"box": [150.0, 150.0, 180.0, 180.0], "conf": 0.15, "cls": 0, "class_name": "Fragment"}
        pred_pellet = {"box": [151.0, 149.0, 181.0, 179.0], "conf": 0.10, "cls": 1, "class_name": "Pellet"}
        
        wbf_merged = merge_predictions_wbf([pred_fragment, pred_pellet], iou_thresh=0.50)
        self.assertEqual(len(wbf_merged), 2, "WBF must preserve multi-class predictions without merging across classes.")
        classes = {p["class_name"] for p in wbf_merged}
        self.assertEqual(classes, {"Fragment", "Pellet"})

    def test_multiple_overlapping_predictions(self):
        """Multiple redundant detections of one particle cluster must collapse to exactly one fused prediction."""
        redundant_preds = [
            {"box": [300.0 + i*0.5, 300.0, 320.0 + i*0.5, 320.0], "conf": 0.10 + i*0.02, "cls": 0, "class_name": "Fragment"}
            for i in range(5)
        ]
        merged = merge_predictions_wbf(redundant_preds, iou_thresh=0.50)
        self.assertEqual(len(merged), 1, "5 overlapping redundant boxes must fuse into 1 box.")
        self.assertAlmostEqual(merged[0]["conf"], 0.18, places=2)

    def test_particles_crossing_tile_boundary(self):
        """A particle straddling a tile boundary must be transformed back to correct global coordinates."""
        tile_coords = [100, 100, 300, 300]
        # Box inside tile near left boundary
        tile_box = [5.0, 50.0, 25.0, 70.0]
        global_box = transform_box_to_image(tile_box, tile_coords, img_w=400, img_h=400)
        
        self.assertEqual(global_box, [105.0, 150.0, 125.0, 170.0])
        self.assertTrue(0 <= global_box[0] <= 400)
        self.assertTrue(0 <= global_box[1] <= 400)

if __name__ == "__main__":
    unittest.main()
