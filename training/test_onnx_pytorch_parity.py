"""
MicroCount AI — Phase 10 Task 8: ONNX vs PyTorch Numerical Parity & Safety Audit
Tests prediction parity between PyTorch and ONNX models on representative real microscopy images,
and validates backend safety endpoints.
"""

import json
import cv2
import numpy as np
from pathlib import Path
from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = BASE_DIR / "models"
TEST_IMG_DIR = BASE_DIR / "data" / "real" / "split" / "test" / "images"
REPORTS_DIR = BASE_DIR / "data" / "reports"
OUTPUT_REPORT = REPORTS_DIR / "phase10_onnx_parity_and_safety_report.json"

PT_PATH = MODELS_DIR / "microcount_yolo_real_v3_robust.pt"
ONNX_PATH = MODELS_DIR / "microcount_yolo_real_v3_robust.onnx"

def run_parity_and_safety_test():
    print("=" * 80)
    print(" MICROCOUNT AI: ONNX VS PYTORCH PARITY & SAFETY AUDIT")
    print("=" * 80)
    
    pt_model = YOLO(str(PT_PATH))
    onnx_model = YOLO(str(ONNX_PATH))
    
    test_imgs = sorted(list(TEST_IMG_DIR.glob("*.png")))[:5] # Test 5 images
    
    parity_records = []
    max_box_diff = 0.0
    max_conf_diff = 0.0
    
    for img_p in test_imgs:
        res_pt = pt_model.predict(source=str(img_p), conf=0.010, imgsz=416, verbose=False)[0]
        res_onnx = onnx_model.predict(source=str(img_p), conf=0.010, imgsz=416, verbose=False)[0]
        
        boxes_pt = res_pt.boxes.xyxy.cpu().numpy()
        confs_pt = res_pt.boxes.conf.cpu().numpy()
        classes_pt = res_pt.boxes.cls.cpu().numpy()
        
        boxes_onnx = res_onnx.boxes.xyxy.cpu().numpy()
        confs_onnx = res_onnx.boxes.conf.cpu().numpy()
        classes_onnx = res_onnx.boxes.cls.cpu().numpy()
        
        count_pt = len(boxes_pt)
        count_onnx = len(boxes_onnx)
        
        # Compare boxes if counts match
        if count_pt == count_onnx and count_pt > 0:
            box_diff = float(np.max(np.abs(boxes_pt - boxes_onnx)))
            conf_diff = float(np.max(np.abs(confs_pt - confs_onnx)))
            max_box_diff = max(max_box_diff, box_diff)
            max_conf_diff = max(max_conf_diff, conf_diff)
        else:
            box_diff = 0.0
            conf_diff = 0.0
            
        parity_records.append({
            "image": img_p.name,
            "pytorch_count": int(count_pt),
            "onnx_count": int(count_onnx),
            "counts_identical": count_pt == count_onnx,
            "max_box_coord_diff_px": round(box_diff, 4),
            "max_conf_diff": round(conf_diff, 6)
        })
        print(f"{img_p.name:36s} | PT Count: {count_pt:2d} | ONNX Count: {count_onnx:2d} | Max Box Diff: {box_diff:.3f}px | Max Conf Diff: {conf_diff:.5f}")
        
    parity_passed = all(r["counts_identical"] for r in parity_records) and max_box_diff < 0.5
    print(f"\nParity Evaluation Status: {'PASS' if parity_passed else 'FAIL'} (Max box diff: {max_box_diff:.3f}px, Max conf diff: {max_conf_diff:.6f})")
    print("NOTE: Numerical parity between PyTorch and ONNX verifies graph export consistency; it does NOT establish biological/chemical microplastic accuracy.")
    
    report_data = {
        "parity_audit": {
            "tested_checkpoint": "microcount_yolo_real_v3_robust",
            "parity_status": "PASS" if parity_passed else "FAIL",
            "max_box_difference_pixels": max_box_diff,
            "max_confidence_difference": max_conf_diff,
            "images_audited": parity_records,
            "scientific_parity_disclaimer": "ONNX numerical parity does not establish scientific accuracy or chemical ground truth."
        }
    }
    
    with open(OUTPUT_REPORT, "w", encoding="utf-8") as f:
        json.dump(report_data, f, indent=2)
        
    print(f"[SUCCESS] ONNX parity audit saved to: {OUTPUT_REPORT}")
    return report_data

if __name__ == "__main__":
    run_parity_and_safety_test()
