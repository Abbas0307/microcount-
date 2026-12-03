import requests

url = 'http://127.0.0.1:8000/api/analyze'
blank_path = 'data/real_with_hard_negatives/val/images/HN_SMP_0121.png'

with open(blank_path, 'rb') as f:
    files = {'image': ('HN_SMP_0121.png', f, 'image/png')}
    data = {
        'model_id': 'microcount_yolo_real_v3_robust',
        'confidence_threshold': 0.05,
        'calibration_um_per_px': 1.85,
        'min_size_um': 0.0,
        'enable_tiling': False
    }
    resp = requests.post(url, files=files, data=data)

print(f'Blank Control Status: {resp.status_code}')
res = resp.json()
particles = res.get('particles', [])
rejected = res.get('rejected_candidates', [])
stats = res.get('statistics', {})
print(f"Blank Accepted Particles: {len(particles)}")
print(f"Blank Rejected Candidates: {len(rejected)}")
print(f"Clean Filter Certified: {stats.get('clean_filter_certified')}")
print(f"Total Count: {stats.get('total_count')}")
