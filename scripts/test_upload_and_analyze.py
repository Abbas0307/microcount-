import os
import requests
import json

URL = "http://127.0.0.1:8000/api/analyze"

test_files = [
    ("Visible Fibres (Nylon)", "data/external/sombsuk_2025/nylon_images/Nylon/Nylon (11).jpg"),
    ("Fragments (PE)", "data/external/sombsuk_2025/pe_images/PE/PE (341).jpg"),
    ("Film / Flakes (PE)", "data/external/sombsuk_2025/pe_images/PE/PE (350).jpg"),
    ("Mixed Specimen", "data/real/split/val/images/REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_10.png"),
    ("Small Particles", "data/real/split/val/images/REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_11.png"),
    ("Blank Membrane (Negative)", "data/background/SMP_0001.png"),
    ("Composite / Stitch", "data/composite_field_2172x724.png")
]

print("=== RUNNING API INFERENCE AUDIT ON REAL IMAGES ===")
results = []
for label, filepath in test_files:
    if not os.path.exists(filepath):
        print(f"File not found: {filepath}")
        continue
    with open(filepath, "rb") as f:
        files = {"image": (os.path.basename(filepath), f, "image/jpeg" if filepath.endswith(".jpg") else "image/png")}
        data = {
            "calibration_um_per_px": 1.85,
            "confidence_threshold": 0.05,
            "min_size_um": 5.0,
            "enable_tiling": "true",
            "engine": "neural_network",
            "model_id": "microcount_yolo_real_v3_robust"
        }
        res = requests.post(URL, files=files, data=data)
        if res.status_code == 200:
            resp = res.json()
            particles = resp.get("particles", [])
            stats = resp.get("statistics", {})
            class_counts = stats.get("class_counts", {})
            print(f"\n[{label}] {os.path.basename(filepath)}")
            print(f"  Status: {resp.get('status')}")
            print(f"  Total Particles: {len(particles)}")
            print(f"  Class Counts: {class_counts}")
            print(f"  Total count in stats: {stats.get('total_count')}")
            print(f"  Reconciliation match: {len(particles) == sum(class_counts.values())}")
            print(f"  Pipeline time: {resp.get('total_pipeline_time_ms', 0)} ms")
            print(f"  Composite alert: {resp.get('is_composite_detected')}")
            results.append({
                "label": label,
                "file": os.path.basename(filepath),
                "particles": len(particles),
                "classes": class_counts,
                "reconciled": len(particles) == sum(class_counts.values())
            })
        else:
            print(f"\n[{label}] {os.path.basename(filepath)} FAILED: HTTP {res.status_code}")
            print(res.text[:300])

with open("data/reports/audit_api_real_images_test.json", "w") as out:
    json.dump(results, out, indent=2)
