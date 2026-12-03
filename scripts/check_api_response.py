#!/usr/bin/env python3
"""Quick check of live API response for reference image."""
import requests, json, base64

with open('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png', 'rb') as f:
    b64 = base64.b64encode(f.read()).decode()

resp = requests.post(
    'http://127.0.0.1:8000/api/analyze',
    json={'image_b64': b64, 'filename': 'Microplastics_on_a_Fibrous_Membrane_1448x1086.png'},
    timeout=30
)
data = resp.json()
particles = data.get('particles', [])
print(f"Total particles returned: {len(particles)}")
for p in particles:
    pid = p['id']
    cls = p.get('class_name', '?')
    conf = p.get('confidence', 0)
    bbox = p.get('bbox', [])
    fl = p.get('feret_length_px', '?')
    fw = p.get('feret_width_px', '?')
    ar = p.get('aspect_ratio', '?')
    circ = p.get('circularity', '?')
    poly = p.get('polygon', [])
    print(f"  {pid}: {cls:15s} conf={conf:.2f}  bbox={bbox}  fL={fl} fW={fw} AR={ar} circ={circ} poly_verts={len(poly)}")
