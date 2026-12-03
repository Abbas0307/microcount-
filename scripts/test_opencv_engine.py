import os
import requests

URL = "http://127.0.0.1:8000/api/analyze"
for img_path in ["data/validation/images/SMP_0006.png", "data/real/split/train/images/REAL_PS_SDS_0.01mM_PS_3.1_10_7_21.png"]:
    with open(img_path, "rb") as f:
        files = {"image": (os.path.basename(img_path), f, "image/png")}
        data = {
            "calibration_um_per_px": 1.85,
            "confidence_threshold": 0.05,
            "min_size_um": 5.0,
            "enable_tiling": "true",
            "engine": "opencv_baseline",
            "model_id": "microcount_yolo_real_v3_robust"
        }
        res = requests.post(URL, files=files, data=data)
        resp = res.json()
        print(f"Image: {os.path.basename(img_path)}")
        print(f"  Engine: opencv_baseline")
        print(f"  Total: {len(resp.get('particles', []))}")
        print(f"  Class counts: {resp.get('statistics', {}).get('class_counts')}")
        if resp.get("particles"):
            sample_pt = resp["particles"][0]
            print(f"  Sample Particle: ID={sample_pt.get('id')}, class={sample_pt.get('class_name')}, aspect_ratio={sample_pt.get('pixels', {}).get('aspect_ratio')}")
