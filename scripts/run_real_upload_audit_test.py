import requests, json

test_cases = [
    ('Standard 400x400 Real Crop', 'data/real/images/REAL_PE_SDS_0.01mM_10_PE_3.1_10_7_13.png'),
    ('Large Field 800x800 Micrograph', 'data/scratch/test_field_800x800.png'),
    ('Blank Negative Control', 'data/hard_negatives/SMP_0001.png'),
    ('Composite Figure 2172x724', 'data/scratch/composite_field_2172x724.png'),
    ('Darkfield Low-Luminance', 'data/scratch/Nylon (11).jpg')
]

url = 'http://127.0.0.1:8000/api/analyze'

for name, path in test_cases:
    print(f'=== Testing Live API: {name} ===')
    with open(path, 'rb') as f:
        files = {'image': (path.split('/')[-1], f, 'image/png' if path.endswith('.png') else 'image/jpeg')}
        data = {
            'confidence_threshold': 0.05,
            'enable_tiling': 'true',
            'calibration_factor': 1.0
        }
        res = requests.post(url, files=files, data=data)
    
    print(f'HTTP Status: {res.status_code}')
    if res.status_code == 200:
        d = res.json()
        status = d.get('status')
        dets = d.get('detections', [])
        counts = d.get('morphology_counts', {})
        tiling = d.get('tiling_applied')
        timing = d.get('pipeline_timings_ms', {})
        print(f'Status: {status} | Tiling Applied: {tiling} | Total Detections: {len(dets)}')
        print(f'Morphology Counts: {counts}')
        print(f'Timings: {timing}')
        if d.get('warning'):
            print('Warning:', d.get('warning'))
        if d.get('diagnostics'):
            print('Diagnostics:', d.get('diagnostics'))
    else:
        print('Response Error:', res.text[:200])
