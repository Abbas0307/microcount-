#!/usr/bin/env python3
"""
Diagnostic script: runs the segmentation engine and generates an annotated output image.
"""
import sys
import os
import json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

import cv2
import numpy as np
from experimental_segmentation import ExperimentalInstanceSegmentationEngine

img_path = 'data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png'
img = cv2.imread(img_path)
if img is None:
    print(f"ERROR: Could not read {img_path}")
    sys.exit(1)

h, w = img.shape[:2]
print(f"Image: {w}x{h}")

particles, diag = ExperimentalInstanceSegmentationEngine.segment_and_analyze(
    img,
    confidence_threshold=0.05,
    calibration_um_per_px=0.0,
    enable_tiling=True
)

print(f"\nDiagnostics: {json.dumps(diag, indent=2)}")
print(f"\nParticles ({len(particles)}):")
for p in particles:
    pid = p['id']
    cls = p['class_name']
    conf = p['confidence']
    bbox = p['bbox']
    fl = p.get('feret_length_px', '?')
    fw = p.get('feret_width_px', '?')
    ar = p.get('aspect_ratio', '?')
    circ = p.get('circularity', '?')
    area = p.get('mask_area_px', '?')
    poly = p.get('polygon', [])
    print(f"  {pid}: {cls:15s} conf={conf:.2f}  fL={fl} fW={fw} AR={ar} circ={circ} area={area}")
    print(f"         bbox={bbox}  poly_verts={len(poly)}")

# Draw annotated overlay
vis = img.copy()
CLASS_COLORS = {
    "Fibre": (220, 100, 32),
    "Fragment": (6, 119, 217),
    "Film": (136, 148, 13),
    "Pellet": (74, 163, 22),
    "Unclassified": (12, 88, 234)
}

for p in particles:
    cls = p.get('class_name', 'Unclassified')
    color = CLASS_COLORS.get(cls, (128, 128, 128))
    poly = p.get('polygon', [])
    if len(poly) >= 3:
        pts = np.array(poly, dtype=np.int32).reshape((-1, 1, 2))
        overlay = vis.copy()
        cv2.fillPoly(overlay, [pts], color)
        cv2.addWeighted(overlay, 0.35, vis, 0.65, 0, vis)
        cv2.polylines(vis, [pts], True, color, 2)
    
    bbox = p.get('bbox', [])
    if len(bbox) == 4:
        bx1, by1, bx2, by2 = int(bbox[0]), int(bbox[1]), int(bbox[2]), int(bbox[3])
        cv2.rectangle(vis, (bx1, by1), (bx2, by2), color, 1)
        label = f"{p['id']}: {cls} {p['confidence']:.0%}"
        cv2.putText(vis, label, (bx1, max(0, by1 - 4)), cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1, cv2.LINE_AA)

out_path = 'data/real_user_uploads/diagnostic_overlay.png'
cv2.imwrite(out_path, vis)
print(f"\nSaved annotated overlay to {out_path}")
