import requests

URL = "http://127.0.0.1:8000/api/analyze"
p = "data/external/sombsuk_2025/nylon_images/Nylon/Nylon (11).jpg"
with open(p, "rb") as f:
    files = {"image": ("Nylon (11).jpg", f, "image/jpeg")}
    data = {
        "calibration_um_per_px": 1.85,
        "confidence_threshold": 0.05,
        "min_size_um": 5.0,
        "enable_tiling": "true",
        "engine": "neural_network",
        "model_id": "microcount_yolo_real_v3_robust"
    }
    res = requests.post(URL, files=files, data=data)
    print("Response JSON:")
    print(res.json())
