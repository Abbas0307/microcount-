import os
import json
from pathlib import Path
import pytest
from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
VAL_IMG_DIR = DATA_DIR / "real_with_hard_negatives" / "val" / "images"
VAL_LBL_DIR = DATA_DIR / "real_with_hard_negatives" / "val" / "labels"

def test_01_authoritative_dataset_counts():
    train_imgs = list((DATA_DIR / "real_with_hard_negatives" / "train" / "images").glob("*.png"))
    val_imgs = list(VAL_IMG_DIR.glob("*.png"))
    test_imgs = list((DATA_DIR / "real_with_hard_negatives" / "test" / "images").glob("*.png"))
    
    assert len(train_imgs) == 84, f"Expected 84 train images, found {len(train_imgs)}"
    assert len(val_imgs) == 21, f"Expected 21 val images, found {len(val_imgs)}"
    assert len(test_imgs) == 14, f"Expected 14 test images, found {len(test_imgs)}"
    
    # Total annotations check
    val_lbls = list(VAL_LBL_DIR.glob("*.txt"))
    val_gt = sum(len([l for l in open(f).read().splitlines() if l.strip()]) for f in val_lbls)
    assert val_gt == 68, f"Expected 68 validation GT annotations, found {val_gt}"

def test_02_gt_mathematical_invariant_on_validation():
    # Load Phase 31 evaluation results
    res_path = DATA_DIR / "reports" / "phase31_scientific_evaluation_results.json"
    assert res_path.exists(), "Phase 31 scientific evaluation results not found"
    
    data = json.load(open(res_path, encoding="utf-8"))
    for mid, res in data.items():
        total_gt = res["total_gt"]
        loc = res["localization"]
        tp = loc["tp"]
        fn = loc["fn"]
        
        # Primary Invariant: GT = TP + FN
        assert tp + fn == total_gt, f"Model {mid}: GT ({total_gt}) != TP ({tp}) + FN ({fn})"
        
        # Classification Invariant: Detection TP = Class Correct TP + Class Confused
        cls_info = res["classification"]
        c_tp = cls_info["class_correct_tp"]
        confused = cls_info["class_confused_detections"]
        assert c_tp + confused == tp, f"Model {mid}: TP ({tp}) != Correct ({c_tp}) + Confused ({confused})"

def test_03_counting_bias_mathematical_consistency():
    res_path = DATA_DIR / "reports" / "phase31_scientific_evaluation_results.json"
    data = json.load(open(res_path, encoding="utf-8"))
    
    for mid, res in data.items():
        total_gt = res["total_gt"]
        total_preds = res["total_preds"]
        signed_bias = res["counting"]["signed_bias"]
        expected_bias = (total_preds - total_gt) / 21.0
        
        # Bias must strictly equal aggregate difference divided by 21 images
        assert abs(signed_bias - expected_bias) < 0.05, f"Model {mid}: Bias ({signed_bias}) mismatch with expected ({expected_bias})"

def test_04_coco_size_stratification_sum():
    res_path = DATA_DIR / "reports" / "phase31_scientific_evaluation_results.json"
    data = json.load(open(res_path, encoding="utf-8"))
    
    for mid, res in data.items():
        sizes = res["size_stratification"]
        total_size_gt = sizes["small_gt"] + sizes["medium_gt"] + sizes["large_gt"]
        assert total_size_gt == 68, f"Model {mid}: Total size GT ({total_size_gt}) != 68"
        assert sizes["small_gt"] == 49, f"Small GT was {sizes['small_gt']}, expected 49"
        assert sizes["medium_gt"] == 17, f"Medium GT was {sizes['medium_gt']}, expected 17"
        assert sizes["large_gt"] == 2, f"Large GT was {sizes['large_gt']}, expected 2"

def test_05_morphometric_calibration_safeguard():
    from backend.measurement import MorphometricAnalyzer
    
    # 1. Calibrated particle
    m_cal = MorphometricAnalyzer.compute_morphometrics(
        box=[10.0, 10.0, 30.0, 50.0], # 20x40 px
        confidence=0.85,
        class_name="Fragment",
        image_shape=(100, 100),
        calibration_um_per_px=1.85
    )
    assert m_cal["is_calibrated"] is True
    assert m_cal["physical"]["length_um"] == round(40.0 * 1.85, 2)
    assert m_cal["physical"]["width_um"] == round(20.0 * 1.85, 2)
    assert m_cal["physical"]["estimated_mass_ug"] is not None
    
    # 2. Uncalibrated particle (calibration = 0 or None)
    m_uncal = MorphometricAnalyzer.compute_morphometrics(
        box=[10.0, 10.0, 30.0, 50.0],
        confidence=0.85,
        class_name="Fragment",
        image_shape=(100, 100),
        calibration_um_per_px=0.0
    )
    assert m_uncal["is_calibrated"] is False
    assert m_uncal["physical"]["length_um"] is None
    assert m_uncal["physical"]["estimated_mass_ug"] is None
    assert m_uncal["pixels"]["feret_length_px"] == 40.0
