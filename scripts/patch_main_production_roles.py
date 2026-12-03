with open("backend/main.py", "r", encoding="utf-8") as f:
    content = f.read()

target1 = '''        "sha256": "9fb1b3d93ac6d976d79022da5f057ef9a2e280f699a00ddc036323ec888cd255",

        "is_reference": False,

        "is_experimental": True

    }

}'''

replacement1 = '''        "sha256": "9fb1b3d93ac6d976d79022da5f057ef9a2e280f699a00ddc036323ec888cd255",

        "is_reference": False,

        "is_experimental": True

    },

    "microcount_yolo_exp_balanced": {

        "id": "microcount_yolo_exp_balanced",

        "name": "YOLO11-Nano Class-Balanced (Experimental)",

        "file": "microcount_yolo_exp_balanced.pt",

        "onnx": None,

        "architecture": "YOLO11-Nano (100 layers, 2.58M parameters)",

        "version": "v2.2.0-exp-balanced",

        "role": "Experimental Research Candidate (Highest mAP@50: 51.5%, NOT Promoted to Production Default)",

        "status_label": "Experimental Research Candidate",

        "sha256": "96b342a4300a7289a8e60a3009b9d8bbf7a78d6b3a60bec8d54097383ed0c04d",

        "is_reference": False,

        "is_experimental": True

    }

}'''

if target1 in content:
    content = content.replace(target1, replacement1, 1)
    print("SUCCESS: Registered microcount_yolo_exp_balanced in AVAILABLE_MODELS")
else:
    print("ERROR: Target 1 not found")

target2 = '"calibration_status": f"{calibration_um_per_px} µm/px" if is_cal_flag else "Uncalibrated (px)",'
replacement2 = '"calibration_status": f"{calibration_um_per_px} µm/px (Dataset-Associated / User-Defined)" if is_cal_flag else "Uncalibrated (Pixel Dimensions Only — px, px²)",'

if target2 in content:
    content = content.replace(target2, replacement2, 1)
    print("SUCCESS: Updated calibration_status label")
else:
    print("ERROR: Target 2 not found")

with open("backend/main.py", "w", encoding="utf-8") as f:
    f.write(content)
