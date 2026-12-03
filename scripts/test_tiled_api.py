import requests

url = 'http://127.0.0.1:8000/api/analyze'
img_path = 'data/real_with_hard_negatives/train/images/REAL_PS_SDS_0.01mM_PS_3.1_10_7_21.png'

with open(img_path, 'rb') as f:
    files = {'image': ('REAL_PS_SDS_0.01mM_PS_3.1_10_7_21.png', f, 'image/png')}
    data = {
        'model_id': 'microcount_yolo_real_v3_robust',
        'confidence_threshold': 0.05,
        'calibration_um_per_px': 1.85,
        'min_size_um': 0.0,
        'enable_tiling': True
    }
    resp = requests.post(url, files=files, data=data)

print(f'Tiled Inference Status: {resp.status_code}')
res = resp.json()
particles = res.get('particles', [])
rejected = res.get('rejected_candidates', [])
print(f"Tiled Accepted Particles: {len(particles)}")
print(f"Tiled Rejected Candidates: {len(rejected)}")
all_in_bounds = all(0 <= p['bbox'][0] <= 400 and 0 <= p['bbox'][1] <= 400 for p in particles)
print(f"All Tiled Coordinates in Image Bounds (400x400): {all_in_bounds}")
