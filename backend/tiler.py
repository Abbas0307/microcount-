#!/usr/bin/env python3
"""
MicroCount AI - Sliding-Window Tiling & Multi-Scale Inference
Enables high-resolution microscopy sample analysis via overlapping tiles and global NMS merge.
"""

import cv2
import numpy as np
from typing import List, Tuple, Dict, Any, Callable

def compute_iou(boxA, boxB):
    """Computes Intersection over Union between two [x1, y1, x2, y2] boxes."""
    xA = max(boxA[0], boxB[0])
    yA = max(boxA[1], boxB[1])
    xB = min(boxA[2], boxB[2])
    yB = min(boxA[3], boxB[3])

    interArea = max(0.0, xB - xA) * max(0.0, yB - yA)
    boxAArea = max(1e-6, (boxA[2] - boxA[0]) * (boxA[3] - boxA[1]))
    boxBArea = max(1e-6, (boxB[2] - boxB[0]) * (boxB[3] - boxB[1]))

    return interArea / float(boxAArea + boxBArea - interArea)

def global_nms(
    detections: List[Dict[str, Any]], 
    iou_threshold: float = 0.45
) -> List[Dict[str, Any]]:
    """
    Applies Non-Maximum Suppression across all projected tile detections.
    """
    if len(detections) == 0:
        return []

    # Sort descending by confidence
    sorted_dets = sorted(detections, key=lambda x: x["confidence"], reverse=True)
    kept_dets = []

    while len(sorted_dets) > 0:
        best = sorted_dets.pop(0)
        kept_dets.append(best)

        remaining = []
        for det in sorted_dets:
            # Only suppress if same class or high overlap
            iou = compute_iou(best["bbox"], det["bbox"])
            if iou < iou_threshold:
                remaining.append(det)
            elif best["class_name"] != det["class_name"] and iou < 0.70:
                remaining.append(det)

        sorted_dets = remaining

    return kept_dets

class SlidingWindowTiler:
    """Tiling manager for large gigapixel or multi-megapixel microscopic filter images."""

    def __init__(self, tile_size: int = 640, overlap: float = 0.20):
        self.tile_size = tile_size
        self.overlap = overlap
        self.stride = int(tile_size * (1.0 - overlap))

    def generate_tiles(self, image: np.ndarray) -> List[Tuple[np.ndarray, int, int, int, int]]:
        """
        Extracts overlapping tiles from the image.
        Returns list of (tile_img, x_min, y_min, tile_w, tile_h)
        """
        h, w = image.shape[:2]
        tiles = []

        y_steps = list(range(0, max(1, h - self.tile_size + self.stride), self.stride))
        if y_steps[-1] + self.tile_size < h:
            y_steps.append(h - self.tile_size)

        x_steps = list(range(0, max(1, w - self.tile_size + self.stride), self.stride))
        if x_steps[-1] + self.tile_size < w:
            x_steps.append(w - self.tile_size)

        for y in y_steps:
            for x in x_steps:
                x_end = min(w, x + self.tile_size)
                y_end = min(h, y + self.tile_size)
                tile = image[y:y_end, x:x_end]
                tiles.append((tile, x, y, x_end - x, y_end - y))

        return tiles

    def process_tiled_inference(
        self,
        image: np.ndarray,
        infer_fn: Callable[[np.ndarray], List[Dict[str, Any]]],
        iou_threshold: float = 0.45
    ) -> List[Dict[str, Any]]:
        """
        Executes sliding window inference and projects detections to full image space.
        """
        h, w = image.shape[:2]

        # If image fits cleanly within single standard window, avoid tiling overhead
        if h <= self.tile_size * 1.2 and w <= self.tile_size * 1.2:
            return infer_fn(image)

        tiles = self.generate_tiles(image)
        all_detections = []

        for tile_img, x_offset, y_offset, tw, th in tiles:
            tile_dets = infer_fn(tile_img)
            for det in tile_dets:
                # Project bounding box back to global image coordinates
                bx1, by1, bx2, by2 = det["bbox"]
                gx1 = min(w, max(0, bx1 + x_offset))
                gy1 = min(h, max(0, by1 + y_offset))
                gx2 = min(w, max(0, bx2 + x_offset))
                gy2 = min(h, max(0, by2 + y_offset))

                projected_det = dict(det)
                projected_det["bbox"] = [gx1, gy1, gx2, gy2]
                all_detections.append(projected_det)

        # Merge overlapping detections via global NMS
        merged_detections = global_nms(all_detections, iou_threshold=iou_threshold)
        return merged_detections
