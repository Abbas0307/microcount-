import requests

URL = "http://127.0.0.1:8000/api/analyze"
for img_name in ["SMP_0006.png", "SMP_0016.png", "SMP_0011.png"]:
    p = f"data/validation/images/{img_name}"
    with open(p, "rb") as f:
        files = {"image": (img_name, f, "image/png")}
        data = {
            "calibration_um_per_px": 1.85,
            "confidence_threshold": 0.05,
            "min_size_um": 5.0,
            "enable_tiling": "true",
            "engine": "neural_network",
            "model_id": "microcount_yolo_trained"  # synthetic baseline was trained on SMP procedural benchmarks
        }
        res = requests.post(URL, files=files, data=data)
        resp = res.json()
        print(f"Image: {img_name}")
        print(f"  Model: microcount_yolo_trained (Synthetic Baseline)")
        print(f"  Total: {len(resp.get('particles', []))}")
        print(f"  Class counts: {resp.get('statistics', {}).get('class_counts')}")
