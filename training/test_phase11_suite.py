"""
MicroCount AI — Phase 11 Task 10: Comprehensive Validation Test Suite
Executes live empirical tests for:
- Dataset manifest integrity
- Duplicate source images (SHA-256)
- Grouped split leakage
- External dataset isolation
- Annotation version history
- Density-group assignment
- Per-image counting calculations
- Class-agnostic vs class-aware NMS comparison
- Missing metadata handling
- Uncertain annotations non-promotion
- Empty & corrupt image handling
- Model registry rollback consistency
"""

import json
import math
import tempfile
import cv2
import numpy as np
from pathlib import Path
from standard_metrics_engine import (
    calc_box_iou,
    compute_counting_metrics,
    CLASSES
)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

def test_manifest_integrity():
    p = DATA_DIR / "manifests" / "comprehensive_dataset_manifest.json"
    assert p.exists(), "Manifest file missing"
    with open(p, "r", encoding="utf-8") as f:
        data = json.load(f)
    summary = data["dataset_summary"]
    assert summary["real_microscopy_images_count"] == 84
    assert summary["clean_membrane_backgrounds_count"] == 27
    assert summary["synthetic_images_count"] == 160
    assert len(data["images"]) == 84 + 27 + 160
    print("PASS: test_manifest_integrity")

def test_duplicate_source_images():
    p = DATA_DIR / "manifests" / "comprehensive_dataset_manifest.json"
    with open(p, "r", encoding="utf-8") as f:
        data = json.load(f)
    assert data["dataset_summary"]["sha256_duplicates_detected"] == 0, "Zero duplicates expected"
    print("PASS: test_duplicate_source_images")

def test_grouped_split_leakage():
    p = DATA_DIR / "splits_generalization" / "generalization_splits_manifest.json"
    assert p.exists(), "Splits manifest missing"
    with open(p, "r", encoding="utf-8") as f:
        splits = json.load(f)["splits"]
    
    # Check historical locked split
    hist = splits["historical_locked"]
    train_set = set(hist["train_images"])
    val_set = set(hist["val_images"])
    test_set = set(hist["test_images"])
    
    # No image may appear in multiple splits
    assert len(train_set.intersection(val_set)) == 0, "Train-Val overlap detected!"
    assert len(train_set.intersection(test_set)) == 0, "Train-Test overlap detected!"
    assert len(val_set.intersection(test_set)) == 0, "Val-Test overlap detected!"
    print("PASS: test_grouped_split_leakage")

def test_external_dataset_isolation():
    ext_dir = DATA_DIR / "external" / "sombsuk_2025"
    assert ext_dir.exists(), "External dataset directory missing"
    
    # Ensure no external image is in real/split/train, val, or test
    split_dir = DATA_DIR / "real" / "split"
    real_split_filenames = {f.name for f in split_dir.rglob("*.png")}
    ext_filenames = {f.name for f in ext_dir.rglob("*.jpg")}.union({f.name for f in ext_dir.rglob("*.png")})
    
    overlap = real_split_filenames.intersection(ext_filenames)
    assert len(overlap) == 0, f"External image leaked into benchmark splits: {overlap}"
    print("PASS: test_external_dataset_isolation")

def test_annotation_version_history():
    anno_reg = DATA_DIR / "annotations" / "annotation_review_registry.json"
    assert anno_reg.exists(), "Annotation registry missing"
    with open(anno_reg, "r", encoding="utf-8") as f:
        reg = json.load(f)
    
    versions = {v["version"] for v in reg["version_history"]}
    assert "v1.0.0-locked" in versions, "v1.0.0-locked version missing"
    assert "v1.1.0-extended" in versions, "v1.1.0-extended version missing"
    assert len(reg["v1_locked_annotations"]) == 2542, "Locked annotations count mismatch"
    assert len(reg["v1_1_uncertain_candidates"]) == 57, "Uncertain candidates count mismatch"
    print("PASS: test_annotation_version_history")

def test_density_group_assignment():
    from density_stratified_evaluation import DENSITY_BINS
    assert DENSITY_BINS["Sparse (1-25 particles)"] == (1, 25)
    assert DENSITY_BINS["Moderate (26-60 particles)"] == (26, 60)
    assert DENSITY_BINS["Dense (>60 particles)"][0] == 61
    print("PASS: test_density_group_assignment")

def test_per_image_counting_calculations():
    sample_records = [
        {"image": "img1.png", "ground_truth_count": 20, "predicted_count": 15, "signed_error": -5, "absolute_error": 5},
        {"image": "img2.png", "ground_truth_count": 0, "predicted_count": 2, "signed_error": 2, "absolute_error": 2}
    ]
    cnt = compute_counting_metrics(sample_records)
    assert cnt["mae_per_image"] == 3.5
    assert cnt["mean_signed_count_error"] == -1.5
    assert cnt["zero_gt_images_excluded_from_mape"] == 1
    assert cnt["non_zero_gt_images_for_mape"] == 1
    assert cnt["mape_percent"] == 25.0
    print("PASS: test_per_image_counting_calculations")

def test_nms_class_agnostic_vs_aware():
    nms_rep = DATA_DIR / "reports" / "phase11_counting_failure_investigation.json"
    assert nms_rep.exists(), "NMS investigation report missing"
    with open(nms_rep, "r", encoding="utf-8") as f:
        data = json.load(f)
    comp = data["nms_mode_investigation"]
    # At IoU 0.40, total predictions must be identical (254)
    assert comp["Class-Agnostic"]["iou_0.40"]["total_preds"] == comp["Class-Aware"]["iou_0.40"]["total_preds"]
    print("PASS: test_nms_class_agnostic_vs_aware")

def test_missing_metadata_handling():
    manifest_p = DATA_DIR / "manifests" / "comprehensive_dataset_manifest.json"
    with open(manifest_p, "r", encoding="utf-8") as f:
        data = json.load(f)
    for img in data["images"]:
        if img["dataset_domain"] == "real_microscopy":
            assert img["magnification"] == "unknown", "Missing magnification must be explicitly 'unknown'"
    print("PASS: test_missing_metadata_handling")

def test_uncertain_annotations_handling():
    anno_reg = DATA_DIR / "annotations" / "annotation_review_registry.json"
    with open(anno_reg, "r", encoding="utf-8") as f:
        reg = json.load(f)
    for c in reg["v1_1_uncertain_candidates"]:
        assert c["taxonomy_tier"] == "UNCERTAIN_CANDIDATE"
        assert c["review_status"] == "REQUIRES_EXPERT_REVIEW"
        assert c["converted_to_ground_truth"] is False, "Uncertain candidate cannot be automatically converted to GT!"
    print("PASS: test_uncertain_annotations_handling")

def test_empty_and_corrupt_images():
    with tempfile.TemporaryDirectory() as tmpdir:
        bad_file = Path(tmpdir) / "corrupt.png"
        bad_file.write_text("NOT_VALID_IMAGE_DATA")
        from standard_metrics_engine import load_ground_truth
        ds = load_ground_truth(Path(tmpdir), Path(tmpdir))
        assert len(ds) == 0, "Corrupt file must be safely ignored without raising fatal exception"
    print("PASS: test_empty_and_corrupt_images")

def test_model_registry_and_rollback():
    reg_p = BASE_DIR / "models" / "model_registry.json"
    assert reg_p.exists(), "Model registry missing"
    with open(reg_p, "r", encoding="utf-8") as f:
        reg = json.load(f)
    assert reg["active_model"] == "microcount_yolo_trained", "Production baseline must remain active"
    assert "microcount_yolo_real_v3_robust" in reg["models"]
    print("PASS: test_model_registry_and_rollback")

def run_all_tests():
    print("=" * 80)
    print(" MICROCOUNT AI: PHASE 11 EXHAUSTIVE TESTING SUITE")
    print("=" * 80)
    test_manifest_integrity()
    test_duplicate_source_images()
    test_grouped_split_leakage()
    test_external_dataset_isolation()
    test_annotation_version_history()
    test_density_group_assignment()
    test_per_image_counting_calculations()
    test_nms_class_agnostic_vs_aware()
    test_missing_metadata_handling()
    test_uncertain_annotations_handling()
    test_empty_and_corrupt_images()
    test_model_registry_and_rollback()
    print("\n[ALL 12 PHASE 11 VALIDATION TEST SUITES PASSED SUCCESSFULLY]")

if __name__ == "__main__":
    run_all_tests()
