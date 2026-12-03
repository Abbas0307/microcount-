import requests

with open('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png', 'rb') as f:
    resp = requests.post(
        'http://127.0.0.1:8000/api/analyze',
        files={'image': ('Microplastics_on_a_Fibrous_Membrane_1448x1086.png', f, 'image/png')},
        data={'model_id': 'microcount_yolo_exp_segmentation', 'confidence_threshold': '0.05'}
    )

print('API Status code:', resp.status_code)
data = resp.json()
print('Total detected particles:', len(data.get('particles', [])))
for p in data.get('particles', []):
    pid = p.get('id')
    cname = p.get('class_name')
    conf = p.get('confidence', 0)
    status = p.get('classification_status')
    box = p.get('bbox')
    print(f" - {pid}: {cname:12s} ({conf*100:4.1f}%) status={status} box={box}")
