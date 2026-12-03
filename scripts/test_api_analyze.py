import requests
import json

url = "http://127.0.0.1:8000/api/analyze"
img_path = "data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png"

with open(img_path, "rb") as f:
    files = {"image": ("Microplastics_on_a_Fibrous_Membrane_1448x1086.png", f, "image/png")}
    data = {"confidence_threshold": 0.05, "model_id": "microcount_yolo_exp_segmentation"}
    r = requests.post(url, files=files, data=data)

res = r.json()
print("Status:", res.get("status"))
print("Engine:", res.get("engine_used"))
particles = res.get("particles", [])
print(f"Detected Particles ({len(particles)}):")

for p in particles:
    pid = p.get("id")
    cname = p.get("class_name")
    conf = p.get("confidence")
    bbox = p.get("bbox")
    area = p.get("mask_area_px")
    circ = p.get("circularity")
    peri = p.get("perimeter_px")
    poly_len = len(p.get("polygon") or [])
    print(f"  {pid:8s} | {cname:12s} | conf: {conf:4.2f} | bbox: {bbox} | area: {area:8.1f} px2 | peri: {peri:6.1f} px | circ: {circ:5.3f} | poly_pts: {poly_len}")
