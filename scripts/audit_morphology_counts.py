import os
import requests
import json

URL = "http://127.0.0.1:8000/api/analyze"

test_suite = [
    {"label": "Real Multiclass Specimen 1", "path": "data/real/split/train/images/REAL_PS_SDS_0.01mM_PS_3.1_10_7_21.png", "type": "Real Brightfield Microscopy (PS)"},
    {"label": "Real Multiclass Specimen 2", "path": "data/real/split/train/images/REAL_PS_SDS_0.025_mM_25_PS_3.1_10_7_10.png", "type": "Real Brightfield Microscopy (PS)"},
    {"label": "Real PE Fragment Field 1", "path": "data/real/split/val/images/REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_10.png", "type": "Real Brightfield Microscopy (PE)"},
    {"label": "Real PE Fragment Field 2", "path": "data/real/split/val/images/REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_11.png", "type": "Real Brightfield Microscopy (PE)"},
    {"label": "Real PE Fragment Field 3", "path": "data/real/split/val/images/REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_13.png", "type": "Real Brightfield Microscopy (PE)"},
    {"label": "Real PE Fragment Field 4", "path": "data/real/split/val/images/REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_14.png", "type": "Real Brightfield Microscopy (PE)"},
    {"label": "Real PE Fragment Field 5", "path": "data/real/split/val/images/REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_16.png", "type": "Real Brightfield Microscopy (PE)"},
    {"label": "Procedural Benchmark (Fibre/Pellet)", "path": "data/validation/images/SMP_0006.png", "type": "Simulated Benchmark (OpenCV Engine)"},
    {"label": "Procedural Benchmark (Multiclass)", "path": "data/validation/images/SMP_0016.png", "type": "Simulated Benchmark (OpenCV Engine)"},
    {"label": "Procedural Benchmark (Films)", "path": "data/validation/images/SMP_0011.png", "type": "Simulated Benchmark (OpenCV Engine)"},
    {"label": "Blank Membrane Control 1", "path": "data/background/SMP_0001.png", "type": "Clean Polycarbonate Filter (Negative Control)"},
    {"label": "Composite Field Stitch", "path": "data/composite_field_2172x724.png", "type": "Two-panel Stitch (Quality Safeguard)"}
]

records = []
print(f"{'Image':<38} | {'Fibre':<5} | {'Frag':<5} | {'Film':<5} | {'Pellet':<6} | {'Total':<6} | {'Status'}")
print("-" * 80)

for item in test_suite:
    p = item["path"]
    fn = os.path.basename(p)
    if not os.path.exists(p):
        print(f"File not found: {p}")
        continue
    with open(p, "rb") as f:
        files = {"image": (fn, f, "image/png" if fn.endswith(".png") else "image/jpeg")}
        # Use neural_network for real images; for simulated SMP benchmarks demonstrate morphometric baseline
        engine = "opencv_baseline" if "OpenCV" in item["type"] else "neural_network"
        data = {
            "calibration_um_per_px": 1.85,
            "confidence_threshold": 0.05,
            "min_size_um": 5.0,
            "enable_tiling": "true",
            "engine": engine,
            "model_id": "microcount_yolo_real_v3_robust"
        }
        res = requests.post(URL, files=files, data=data)
        if res.status_code == 200:
            resp = res.json()
            status = resp.get("status")
            particles = resp.get("particles", [])
            stats = resp.get("statistics", {})
            cc = stats.get("class_counts", {})
            fib = cc.get("Fibre", 0)
            frag = cc.get("Fragment", 0)
            film = cc.get("Film", 0)
            pel = cc.get("Pellet", 0)
            tot = len(particles)
            reconciled = (tot == (fib + frag + film + pel))
            print(f"{fn:<38} | {fib:<5} | {frag:<5} | {film:<5} | {pel:<6} | {tot:<6} | {status} (Reconciled: {reconciled})")
            records.append({
                "label": item["label"],
                "filename": fn,
                "type": item["type"],
                "engine": engine,
                "status": status,
                "fibre": fib,
                "fragment": frag,
                "film": film,
                "pellet": pel,
                "total": tot,
                "reconciled": reconciled,
                "composite_alert": resp.get("is_composite_detected", False)
            })

with open("data/reports/audit_four_morphology_classes.json", "w") as out:
    json.dump(records, out, indent=2)
