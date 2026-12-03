import os
import json
import hashlib
from pathlib import Path
import pytest

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = DATA_DIR / "reports"

FROZEN_CONFIG_HASH = "da119d7f2e8fd69c1685a30fe39dce9de6a892b62a86c312de2617eceecbbf94"

FROZEN_CHECKPOINT_HASHES = {
    "microcount_yolo_trained.pt": "b12d88020b812bb54a5a81244961e9771034ceadbfab6d38bf26a3bec03bfd7a",
    "microcount_yolo_real_v3_robust.pt": "099083f38e9e7b59e0b7bfd59037082856d07aae85aa4167c743d744e5c376d3",
    "microcount_yolo_hard_negative.pt": "9fb1b3d93ac6d976d79022da5f057ef9a2e280f699a00ddc036323ec888cd255",
    "microcount_yolo11n_p2_gpu_trained.pt": "4efd5cbcd269860a4b434d3dc265c42321274e1b5272c98052f2af05db79316c"
}

def test_01_frozen_evaluation_config_hash():
    cfg_file = REPORTS_DIR / "phase32_frozen_evaluation_config.json"
    assert cfg_file.exists(), "Frozen evaluation configuration missing"
    raw_bytes = cfg_file.read_bytes()
    curr_hash = hashlib.sha256(raw_bytes).hexdigest()
    assert curr_hash == FROZEN_CONFIG_HASH, f"Config hash mismatch! Expected {FROZEN_CONFIG_HASH}, got {curr_hash}"

def test_02_model_checkpoint_hashes_frozen():
    for name, expected_hash in FROZEN_CHECKPOINT_HASHES.items():
        pt_path = BASE_DIR / "models" / name
        assert pt_path.exists(), f"Model checkpoint {name} missing"
        curr_hash = hashlib.sha256(pt_path.read_bytes()).hexdigest()
        assert curr_hash == expected_hash, f"Checkpoint {name} hash modified! Expected {expected_hash}, got {curr_hash}"

def test_03_locked_test_mathematical_invariants():
    test_res_file = REPORTS_DIR / "phase32_locked_test_results.json"
    assert test_res_file.exists(), "Locked test results missing"
    data = json.load(open(test_res_file, encoding="utf-8"))
    
    for mid, res in data.items():
        total_gt = res["total_gt"]
        assert total_gt == 655, f"Expected 655 GT particles, got {total_gt}"
        
        loc = res["localization"]
        tp = loc["tp"]
        fn = loc["fn"]
        # Primary Invariant: GT = TP + FN
        assert tp + fn == 655, f"Model {mid}: TP ({tp}) + FN ({fn}) != 655"
        
        # Classification Invariant: Detection TP = Class Correct TP + Class Confused
        cls_info = res["classification"]
        c_tp = cls_info["class_correct_tp"]
        confused = cls_info["class_confused_detections"]
        assert c_tp + confused == tp, f"Model {mid}: TP ({tp}) != Correct ({c_tp}) + Confused ({confused})"

def test_04_dataset_split_inventory():
    DATA_SPLIT_DIR = DATA_DIR / "real_with_hard_negatives"
    train_imgs = list((DATA_SPLIT_DIR / "train" / "images").glob("*.png"))
    val_imgs = list((DATA_SPLIT_DIR / "val" / "images").glob("*.png"))
    test_imgs = list((DATA_SPLIT_DIR / "test" / "images").glob("*.png"))
    
    assert len(train_imgs) == 84
    assert len(val_imgs) == 21
    assert len(test_imgs) == 14
    
    # 0 split overlap
    assert len(set(f.name for f in train_imgs) & set(f.name for f in test_imgs)) == 0
    assert len(set(f.name for f in val_imgs) & set(f.name for f in test_imgs)) == 0

def test_05_phase32_screenshots_exist():
    shots = [
        "PHASE32_AI_LAB_GENUINE_SPECIMEN.png",
        "PHASE32_AI_LAB_NEGATIVE_CONTROL.png",
        "PHASE32_AI_LAB_COMPOSITE_SAFEGUARD.png"
    ]
    for s in shots:
        p = BASE_DIR / "screenshots" / s
        assert p.exists(), f"Screenshot {s} missing"
        assert p.stat().st_size > 100000, f"Screenshot {s} too small"
