import requests, json

url = 'http://127.0.0.1:8000/api/analyze'
img_path = 'data/real_with_hard_negatives/train/images/REAL_PS_SDS_0.01mM_PS_3.1_10_7_21.png'

with open(img_path, 'rb') as f:
    files = {'image': ('REAL_PS_SDS_0.01mM_PS_3.1_10_7_21.png', f, 'image/png')}
    data = {
        'model_id': 'microcount_yolo_real_v3_robust',
        'confidence_threshold': 0.05,
        'calibration_um_per_px': 1.85,
        'min_size_um': 0.0,
        'enable_tiling': False
    }
    resp = requests.post(url, files=files, data=data)

print(f'Status Code: {resp.status_code}')
if resp.status_code == 200:
    res = resp.json()
    particles = res.get('particles', [])
    rejected = res.get('rejected_candidates', [])
    breakdown = res.get('diagnostic_breakdown', {})
    stats = res.get('statistics', {})
    
    print(f"Engine Used: {res.get('engine_used')}")
    print(f"Accepted Particles: {len(particles)}")
    print(f"Rejected Candidates: {len(rejected)}")
    print(f"Diagnostic Breakdown: {breakdown.get('raw_candidates', 0)} raw, {breakdown.get('removed_by_confidence', 0)} removed by conf")
    print(f"Total Count in Stats: {stats.get('total_count')}")
    
    # Check perimeters
    perims = [p['pixels']['perimeter_px'] for p in particles]
    circs = [p['pixels']['circularity'] for p in particles]
    all_positive = all(p > 0 for p in perims)
    circ_valid = all(0.0 <= c <= 1.0 for c in circs)
    print(f"All Perimeters Positive: {all_positive} (Min: {min(perims):.1f} px, Max: {max(perims):.1f} px)")
    print(f"All Circularities [0, 1]: {circ_valid} (Min: {min(circs):.3f}, Max: {max(circs):.3f})")
    
    # Sample particle
    p0 = particles[0]
    print(f"\nSample Particle 0: ID={p0['id']} Class={p0['class_name']} Conf={p0['confidence']} BBox={p0['bbox']} Perim={p0['pixels']['perimeter_px']} px")
    
    # Sample rejected
    r0 = rejected[0]
    print(f"Sample Rejected 0: ID={r0['id']} Class={r0['class_name']} Conf={r0['confidence']} Reason={r0['reason']}")
else:
    print(f"Error: {resp.text[:300]}")
