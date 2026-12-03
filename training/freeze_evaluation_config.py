import json
import hashlib
from pathlib import Path

BASE_DIR = Path(".").resolve()
MODELS_DIR = BASE_DIR / "models"
REPORTS_DIR = BASE_DIR / "data" / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

config = {
    "evaluation_phase": "Phase 32 Final Locked-Test Academic Verification",
    "evaluation_date": "2026-11-07",
    "dataset": {
        "name": "MicroCount AI Environmental Microscopy Benchmark",
        "split": "test",
        "image_count": 14,
        "annotation_count": 655,
        "images_path": "data/real_with_hard_negatives/test/images",
        "labels_path": "data/real_with_hard_negatives/test/labels",
        "canonical_classes": {
            "0": "Fibre",
            "1": "Fragment",
            "2": "Film",
            "3": "Pellet"
        }
    },
    "matching_rules": {
        "primary_iou_threshold": 0.50,
        "nms_iou_threshold": 0.40,
        "input_resolution": [416, 416],
        "device": "cpu",
        "matching_strategy": "Greedy IoU with confidence-descending priority",
        "mathematical_invariants": [
            "Total_GT == Detection_TP + Detection_FN",
            "Detection_TP == Class_Correct_TP + Class_Confused_Detections",
            "Signed_Bias == (Total_Predictions - Total_GT) / Image_Count"
        ]
    },
    "models": [
        {
            "id": "candidate_v3_conf05",
            "name": "Candidate v3 Laboratory Reference",
            "checkpoint": "models/microcount_yolo_real_v3_robust.pt",
            "sha256": hashlib.sha256(open("models/microcount_yolo_real_v3_robust.pt", "rb").read()).hexdigest(),
            "operating_confidence": 0.05,
            "role": "Laboratory Reference Standard"
        },
        {
            "id": "p2_assisted_conf20",
            "name": "YOLO11n-P2 GPU Assisted",
            "checkpoint": "models/microcount_yolo11n_p2_gpu_trained.pt",
            "sha256": hashlib.sha256(open("models/microcount_yolo11n_p2_gpu_trained.pt", "rb").read()).hexdigest(),
            "operating_confidence": 0.20,
            "role": "Human-Assisted Research Candidate"
        },
        {
            "id": "p2_high_sensitivity_conf05",
            "name": "YOLO11n-P2 GPU High-Sensitivity",
            "checkpoint": "models/microcount_yolo11n_p2_gpu_trained.pt",
            "sha256": hashlib.sha256(open("models/microcount_yolo11n_p2_gpu_trained.pt", "rb").read()).hexdigest(),
            "operating_confidence": 0.05,
            "role": "High-Sensitivity Research Candidate"
        },
        {
            "id": "model_b_conf01",
            "name": "Model B High-Recall Reference",
            "checkpoint": "models/microcount_yolo_hard_negative.pt",
            "sha256": hashlib.sha256(open("models/microcount_yolo_hard_negative.pt", "rb").read()).hexdigest(),
            "operating_confidence": 0.01,
            "role": "High-Recall Reference Standard"
        },
        {
            "id": "synthetic_baseline_conf25",
            "name": "Production Baseline v1",
            "checkpoint": "models/microcount_yolo_trained.pt",
            "sha256": hashlib.sha256(open("models/microcount_yolo_trained.pt", "rb").read()).hexdigest(),
            "operating_confidence": 0.25,
            "role": "Production Baseline Active"
        }
    ]
}

out_path = REPORTS_DIR / "phase32_frozen_evaluation_config.json"
cfg_bytes = json.dumps(config, indent=2).encode("utf-8")
with open(out_path, "wb") as f:
    f.write(cfg_bytes)

cfg_sha256 = hashlib.sha256(cfg_bytes).hexdigest()
print(f"Frozen configuration written to: {out_path}")
print(f"Frozen Configuration SHA-256: {cfg_sha256}")
