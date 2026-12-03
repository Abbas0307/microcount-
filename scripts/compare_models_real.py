import requests

URL = "http://127.0.0.1:8000/api/analyze"
p = "data/real/split/train/images/REAL_PS_SDS_0.01mM_PS_3.1_10_7_21.png"

for m in ["microcount_yolo_real_v3_robust", "microcount_yolo11n_p2_gpu_trained", "microcount_yolo_hard_negative", "microcount_yolo_trained"]:
    with open(p, "rb") as f:
        files = {"image": ("REAL_PS_SDS_0.01mM_PS_3.1_10_7_21.png", f, "image/png")}
        data = {
            "calibration_um_per_px": 1.85,
            "confidence_threshold": 0.05,
            "min_size_um": 5.0,
            "enable_tiling": "true",
            "engine": "neural_network",
            "model_id": m
        }
        res = requests.post(URL, files=files, data=data)
        resp = res.json()
        print(f"Model: {m}")
        print(f"  Status: {resp.get('status')}")
        print(f"  Total: {len(resp.get('particles', []))}")
        print(f"  Class counts: {resp.get('statistics', {}).get('class_counts')}")
