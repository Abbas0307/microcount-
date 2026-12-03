#!/usr/bin/env python3
"""
Inspect specific candidate regions in the original image.
Saves crops of each candidate's bounding box region.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

import cv2
import numpy as np
from experimental_segmentation import ExperimentalInstanceSegmentationEngine

img_path = 'data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png'
img = cv2.imread(img_path)
h, w = img.shape[:2]

particles, _ = ExperimentalInstanceSegmentationEngine.segment_and_analyze(
    img, confidence_threshold=0.05
)

out_dir = 'data/real_user_uploads/candidate_crops'
os.makedirs(out_dir, exist_ok=True)

CLASS_COLORS = {
    "Fibre": (220, 100, 32),
    "Fragment": (6, 119, 217),
    "Film": (136, 148, 13),
    "Pellet": (74, 163, 22),
    "Unclassified": (12, 88, 234)
}

for p in particles:
    pid = p['id']
    cls = p.get('class_name', 'Unclassified')
    color = CLASS_COLORS.get(cls, (128, 128, 128))
    bbox = p.get('bbox', [])
    poly = p.get('polygon', [])
    
    if len(bbox) == 4:
        bx1, by1, bx2, by2 = int(bbox[0]), int(bbox[1]), int(bbox[2]), int(bbox[3])
        # Add 30px padding
        pad = 30
        x1 = max(0, bx1 - pad)
        y1 = max(0, by1 - pad)
        x2 = min(w, bx2 + pad)
        y2 = min(h, by2 + pad)
        
        crop = img[y1:y2, x1:x2].copy()
        # Draw polygon on crop
        if len(poly) >= 3:
            pts = np.array([[pt[0] - x1, pt[1] - y1] for pt in poly], dtype=np.int32).reshape((-1, 1, 2))
            overlay = crop.copy()
            cv2.fillPoly(overlay, [pts], color)
            cv2.addWeighted(overlay, 0.4, crop, 0.6, 0, crop)
            cv2.polylines(crop, [pts], True, color, 2)
        
        # Draw bbox
        cv2.rectangle(crop, (bx1-x1, by1-y1), (bx2-x1, by2-y1), color, 1)
        
        label = f"{pid}: {cls} {p['confidence']:.0%}"
        cv2.putText(crop, label, (5, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1, cv2.LINE_AA)
        
        out_path = os.path.join(out_dir, f"{pid}_{cls.lower()}.png")
        cv2.imwrite(out_path, crop)
        print(f"Saved: {out_path} (crop {crop.shape[1]}x{crop.shape[0]})")

print("\nAll crops saved.")
