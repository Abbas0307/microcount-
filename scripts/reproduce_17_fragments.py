import requests
from collections import Counter

url = 'http://127.0.0.1:8000/api/analyze'
candidates = [
    'data/real/images/REAL_PE_SDS_0.01mM_10_PE_3.1_10_7_13.png',
    'data/real_with_hard_negatives/train/images/REAL_PS_SDS_0.01mM_PS_3.1_10_7_21.png',
    'data/real/images/REAL_PET_0.05mg_10_2_15.png'
]

for path in candidates:
    print(f"\n=== Testing {path} ===")
    try:
        with open(path, 'rb') as f:
            files = {'image': ('test.png', f, 'image/png')}
            data = {
                'model_id': 'microcount_yolo_real_v3_robust',
                'confidence_threshold': 0.05,
                'enable_tiling': False
            }
            resp = requests.post(url, files=files, data=data)
        d = resp.json()
        particles = d.get('particles', [])
        print(f"Total Particles: {len(particles)}")
        classes = [p['class_name'] for p in particles]
        confs = [p['confidence'] for p in particles]
        print("Class counts:", Counter(classes))
        if confs:
            print(f"Confidence range: {min(confs)*100:.1f}% to {max(confs)*100:.1f}%")
        for p in particles:
            print(f"  {p['id']}: {p['class_name']} ({p['confidence']*100:.1f}%) bbox={p['bbox']}")
    except Exception as e:
        print("Error:", e)
