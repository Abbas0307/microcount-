#!/usr/bin/env python3
"""Detailed API response checker — metrology fields per particle."""
import requests
import json

with open('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png', 'rb') as f:
    resp = requests.post(
        'http://127.0.0.1:8000/api/analyze',
        files={'image': ('Microplastics_on_a_Fibrous_Membrane_1448x1086.png', f, 'image/png')},
        data={'model_id': 'microcount_yolo_exp_segmentation', 'confidence_threshold': '0.05'},
        timeout=30
    )

print('API Status:', resp.status_code)
data = resp.json()
particles = data.get('particles', [])
print(f"Total particles: {len(particles)}\n")
for p in particles:
    pid = p.get('id', '?')
    cls = p.get('class_name', '?')
    conf = p.get('confidence', 0)
    bbox = p.get('bbox', [])
    fl = p.get('feret_length_px', '?')
    fw = p.get('feret_width_px', '?')
    ar = p.get('aspect_ratio', '?')
    circ = p.get('circularity', '?')
    area = p.get('mask_area_px', '?')
    peri = p.get('perimeter_px', '?')
    poly = p.get('polygon', [])
    print(f"  {pid}: {cls:15s} conf={conf:.2f}  feret_L={fl} feret_W={fw} AR={ar} circ={circ}")
    print(f"         bbox={bbox}  area={area}px²  peri={peri}px  poly_verts={len(poly)}")
