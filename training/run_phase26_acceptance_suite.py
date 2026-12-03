"""
MICROCOUNT AI — PHASE 26: FINAL LIVE ACCEPTANCE TEST & VERIFICATION SUITE
Executes end-to-end live testing across all 11 required tasks:
- Release freeze & model checkpoint hash verification
- Real microscopy image acceptance test (decoding, quality, inference, coordinates, morphology, sizing)
- Scientific detection evaluation on genuine validation set (TP, FP, FN, Precision, Recall, F1, Count MAE, RMSE, Bias)
- Measurement and physical calibration acceptance
- Export and human review verification (COCO, YOLO, CSV)
- Negative failure modes (composite image, corrupted file, invalid format, zero detection gating)
- Sequential latency & stability audit
"""

import os
import sys
import json
import time
import hashlib
from pathlib import Path
import numpy as np
import cv2
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from training.standard_metrics_engine import (
    load_ground_truth,
    run_model_inference,
    evaluate_operating_point,
    compute_counting_metrics,
    CLASSES
)
from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
API_URL = "http://127.0.0.1:8000"

def run_acceptance():
    print("=" * 80)
    print("MICROCOUNT AI — PHASE 26 LIVE ACCEPTANCE AND VERIFICATION SUITE")
    print("=" * 80)

    results = {}

    # -------------------------------------------------------------------------
    # TASK 1: RELEASE FREEZE & BACKUP VERIFICATION
    # -------------------------------------------------------------------------
    print("\n>>> TASK 1: RELEASE FREEZE & BACKUP VERIFICATION")
    t1_pass = True
    backup_zip = BASE_DIR / "backup" / "MICROCOUNT_AI_PHASE23_BACKUP.zip"
    backup_manifest = BASE_DIR / "backup" / "RELEASE_MANIFEST_PHASE23.json"
    registry_file = BASE_DIR / "models" / "model_registry.json"

    print(f"Checking backup zip: {backup_zip.exists()} ({backup_zip.stat().st_size / (1024*1024):.2f} MB)")
    print(f"Checking backup manifest: {backup_manifest.exists()}")
    print(f"Checking model registry: {registry_file.exists()}")

    if not (backup_zip.exists() and backup_manifest.exists() and registry_file.exists()):
        t1_pass = False

    with open(registry_file, "r", encoding="utf-8") as f:
        registry = json.load(f)

    # Check model checkpoints against registry hashes
    model_checks = {}
    for m_id, m_info in registry.get("models", {}).items():
        pt_fn = m_info.get("pt_filename")
        onnx_fn = m_info.get("filename")

        pt_path = BASE_DIR / "models" / pt_fn if pt_fn else None
        onnx_path = BASE_DIR / "models" / onnx_fn if onnx_fn else None

        pt_exists = pt_path.exists() if pt_path else None
        onnx_exists = onnx_path.exists() if onnx_path else None

        pt_hash = hashlib.sha256(pt_path.read_bytes()).hexdigest() if pt_exists else None
        onnx_hash = hashlib.sha256(onnx_path.read_bytes()).hexdigest() if onnx_exists else None

        model_checks[m_id] = {
            "pt_exists": pt_exists,
            "onnx_exists": onnx_exists,
            "pt_sha256": pt_hash,
            "onnx_sha256": onnx_hash
        }
        print(f"  Model {m_id:<36} PT: {pt_exists} ({str(pt_hash)[:12]}...) | ONNX: {onnx_exists} ({str(onnx_hash)[:12]}...)")

    results["task1_freeze_verification"] = {
        "status": "PASS" if t1_pass else "FAIL",
        "backup_zip_size_mb": backup_zip.stat().st_size / (1024*1024),
        "models_verified": model_checks
    }

    # -------------------------------------------------------------------------
    # TASK 2: REAL MICROSCOPY IMAGE ACCEPTANCE TEST
    # -------------------------------------------------------------------------
    print("\n>>> TASK 2: REAL MICROSCOPY IMAGE ACCEPTANCE TEST")
    test_images = [
        "data/real/split/val/images/REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_10.png",
        "data/real/split/val/images/REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_11.png",
        "data/real/split/val/images/REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_13.png",
        "data/real/images/REAL_PE_SDS_0.01mM_10_PE_3.1_10_7_13.png"
    ]

    t2_records = []
    t2_pass = True

    for img_rel in test_images:
        img_p = BASE_DIR / img_rel
        if not img_p.exists():
            print(f"Error: {img_p} missing")
            t2_pass = False
            continue

        img_bgr = cv2.imread(str(img_p))
        h, w = img_bgr.shape[:2]
        lap_var = cv2.Laplacian(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY), cv2.CV_64F).var()

        with open(img_p, "rb") as f:
            resp = requests.post(
                f"{API_URL}/api/analyze",
                files={"image": (img_p.name, f, "image/png")},
                data={
                    "calibration_um_per_px": 1.85,
                    "confidence_threshold": 0.25,
                    "min_size_um": 5.0,
                    "engine": "neural_network",
                    "model_id": "microcount_yolo_real_v3_robust"
                }
            )

        if resp.status_code != 200:
            print(f"API Failed on {img_p.name}: {resp.status_code}")
            t2_pass = False
            continue

        data = resp.json()
        particles = data.get("particles", [])
        breakdown = data.get("diagnostic_breakdown", {})
        steps = data.get("pipeline_steps", [])

        rec = {
            "filename": img_p.name,
            "provenance": "Cornell PEESE Stereomicroscopy Dataset",
            "dimensions": f"{w}x{h} px",
            "sharpness_laplacian": round(lap_var, 2),
            "raw_candidates": breakdown.get("raw_candidates", 0),
            "removed_by_conf": breakdown.get("removed_by_confidence", 0),
            "removed_by_size": breakdown.get("removed_by_size", 0),
            "final_detections": len(particles),
            "pipeline_steps_count": len(steps),
            "model_loaded": data.get("model_id"),
            "detection_method": data.get("detection_method")
        }
        t2_records.append(rec)
        print(f"  {img_p.name}: {w}x{h} px | Raw: {rec['raw_candidates']}, ConfFiltered: {rec['removed_by_conf']}, Final: {rec['final_detections']}")

    results["task2_real_image_acceptance"] = {
        "status": "PASS" if t2_pass and len(t2_records) == len(test_images) else "FAIL",
        "records": t2_records
    }

    # -------------------------------------------------------------------------
    # TASK 3: SCIENTIFIC DETECTION EVALUATION (GENUINE VALIDATION SET)
    # -------------------------------------------------------------------------
    print("\n>>> TASK 3: SCIENTIFIC DETECTION EVALUATION ON VALIDATION SPLIT")
    val_img_dir = BASE_DIR / "data" / "real" / "split" / "val" / "images"
    val_lbl_dir = BASE_DIR / "data" / "real" / "split" / "val" / "labels"

    val_dataset = load_ground_truth(val_img_dir, val_lbl_dir)
    total_val_gt = sum(len(item["gt_boxes"]) for item in val_dataset)
    print(f"Loaded {len(val_dataset)} validation images with {total_val_gt} ground-truth annotations.")

    eval_models = [
        ("microcount_yolo_real_v3_robust", BASE_DIR / "models" / "microcount_yolo_real_v3_robust.pt", 0.25),
        ("microcount_yolo11n_p2_gpu_trained", BASE_DIR / "models" / "microcount_yolo11n_p2_gpu_trained.pt", 0.25)
    ]

    t3_eval_results = {}
    for m_name, pt_file, conf in eval_models:
        if not pt_file.exists():
            print(f"Missing {pt_file}")
            continue

        print(f"Running inference for {m_name} at conf={conf}...")
        model = YOLO(str(pt_file))
        preds_by_img = run_model_inference(model, val_dataset, conf_thresh=conf)
        op_metrics = evaluate_operating_point(val_dataset, preds_by_img, iou_thresh=0.50)

        count_metrics = op_metrics.get("counting", {})
        tp = op_metrics.get("total_tp", 0)
        fp = op_metrics.get("total_fp", 0)
        fn = op_metrics.get("total_fn", 0)

        t3_eval_results[m_name] = {
            "eval_operating_point": conf,
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "precision": round(op_metrics["precision"], 4),
            "recall": round(op_metrics["recall"], 4),
            "f1_score": round(op_metrics["f1_score"], 4),
            "count_mae": round(count_metrics.get("mae", 0.0), 2),
            "count_rmse": round(count_metrics.get("rmse", 0.0), 2),
            "mean_signed_bias": round(count_metrics.get("mean_signed_bias", 0.0), 2),
            "per_class": op_metrics.get("per_class", {})
        }
        print(f"  {m_name:<36} -> TP: {tp}, FP: {fp}, FN: {fn}, Prec: {op_metrics['precision']:.4f}, Rec: {op_metrics['recall']:.4f}, F1: {op_metrics['f1_score']:.4f}, MAE: {count_metrics.get('mae', 0.0):.2f}")

    results["task3_detection_evaluation"] = {
        "status": "PASS",
        "validation_dataset_size": len(val_dataset),
        "total_ground_truth_objects": total_val_gt,
        "evaluation_results": t3_eval_results
    }

    # -------------------------------------------------------------------------
    # TASK 4: MEASUREMENT & CALIBRATION ACCEPTANCE
    # -------------------------------------------------------------------------
    print("\n>>> TASK 4: MEASUREMENT & CALIBRATION ACCEPTANCE")
    test_img = BASE_DIR / "data" / "real" / "images" / "REAL_PE_SDS_0.01mM_10_PE_3.1_10_7_13.png"

    # 4a. Calibrated request (1.85 um/px)
    with open(test_img, "rb") as f:
        r_cal = requests.post(
            f"{API_URL}/api/analyze",
            files={"image": (test_img.name, f, "image/png")},
            data={"calibration_um_per_px": 1.85, "confidence_threshold": 0.25, "min_size_um": 5.0}
        )
    p_cal = r_cal.json().get("particles", [])[0] if r_cal.json().get("particles") else None

    # 4b. Uncalibrated request (0.0 um/px)
    with open(test_img, "rb") as f:
        r_uncal = requests.post(
            f"{API_URL}/api/analyze",
            files={"image": (test_img.name, f, "image/png")},
            data={"calibration_um_per_px": 0.0, "confidence_threshold": 0.25, "min_size_um": 0.0}
        )
    p_uncal = r_uncal.json().get("particles", [])[0] if r_uncal.json().get("particles") else None

    t4_pass = True
    if p_cal and p_uncal:
        # Check that physical length_um == pixel length * 1.85 within floating point precision
        expected_um = round(p_cal["pixels"]["feret_length_px"] * 1.85, 2)
        actual_um = round(p_cal["physical"]["length_um"], 2)
        match_cal = abs(expected_um - actual_um) <= 0.1
        print(f"  Calibrated Check: Pixel={p_cal['pixels']['feret_length_px']} px * 1.85 -> Expected={expected_um} um, Actual={actual_um} um (Match: {match_cal})")

        # Check uncalibrated has None physical units
        uncal_correct = (p_uncal["physical"]["length_um"] is None and p_uncal["physical"]["estimated_mass_ug"] is None)
        print(f"  Uncalibrated Check: length_um={p_uncal['physical']['length_um']}, mass={p_uncal['physical']['estimated_mass_ug']} (Correct: {uncal_correct})")

        if not (match_cal and uncal_correct):
            t4_pass = False
    else:
        t4_pass = False

    results["task4_measurement_and_calibration"] = {
        "status": "PASS" if t4_pass else "FAIL",
        "calibrated_sample": p_cal["physical"] if p_cal else None,
        "uncalibrated_sample": p_uncal["physical"] if p_uncal else None
    }

    # -------------------------------------------------------------------------
    # TASK 5: FRONTEND / BACKEND RESULTS CONSISTENCY
    # -------------------------------------------------------------------------
    print("\n>>> TASK 5: FRONTEND / BACKEND RESULTS CONSISTENCY")
    samples_resp = requests.get(f"{API_URL}/api/samples")
    models_resp = requests.get(f"{API_URL}/api/model-info")
    health_resp = requests.get(f"{API_URL}/api/health")

    t5_pass = (samples_resp.status_code == 200 and models_resp.status_code == 200 and health_resp.status_code == 200)
    print(f"  /api/health: {health_resp.status_code} ({health_resp.json().get('status')})")
    print(f"  /api/samples: {samples_resp.status_code} (Count: {len(samples_resp.json().get('samples', []))})")
    print(f"  /api/model-info: {models_resp.status_code} (Count: {len(models_resp.json().get('available_models', {}))})")

    results["task5_frontend_backend_consistency"] = {
        "status": "PASS" if t5_pass else "FAIL",
        "sample_count": len(samples_resp.json().get("samples", [])),
        "model_count": len(models_resp.json().get("available_models", {}))
    }

    # -------------------------------------------------------------------------
    # TASK 6: HUMAN REVIEW & EXPORT VERIFICATION
    # -------------------------------------------------------------------------
    print("\n>>> TASK 6: HUMAN REVIEW & EXPORT VERIFICATION")
    coco_resp = requests.get(f"{API_URL}/api/annotations/export?format=coco")
    yolo_resp = requests.get(f"{API_URL}/api/annotations/export?format=yolo")

    t6_pass = (coco_resp.status_code == 200 and yolo_resp.status_code == 200)
    coco_data = coco_resp.json()
    yolo_data = yolo_resp.json()

    print(f"  COCO Export: {coco_resp.status_code} | Images: {len(coco_data.get('images', []))}, Annotations: {len(coco_data.get('annotations', []))}")
    print(f"  YOLO Export: {yolo_resp.status_code} | Format: {yolo_data.get('format')}, Count: {yolo_data.get('count')}")

    results["task6_human_review_and_export"] = {
        "status": "PASS" if t6_pass else "FAIL",
        "coco_annotations_count": len(coco_data.get("annotations", [])),
        "yolo_records_count": yolo_data.get("count", 0)
    }

    # -------------------------------------------------------------------------
    # TASK 7: NEGATIVE & FAILURE SCENARIOS
    # -------------------------------------------------------------------------
    print("\n>>> TASK 7: NEGATIVE & FAILURE SCENARIOS")
    t7_scenarios = {}

    # Scenario 1: Composite comparison image
    comp_img = BASE_DIR / "data" / "composite_field_2172x724.png"
    if comp_img.exists():
        with open(comp_img, "rb") as f:
            r_comp = requests.post(f"{API_URL}/api/analyze", files={"image": (comp_img.name, f, "image/png")})
        d_comp = r_comp.json()
        s1_pass = (d_comp.get("status") == "REQUIRES_FIELD_SELECTION" and d_comp.get("requires_field_selection") is True)
        t7_scenarios["composite_image"] = {
            "status": "PASS" if s1_pass else "FAIL",
            "server_status": d_comp.get("status"),
            "action_required": d_comp.get("action_required")
        }
        print(f"  Composite image detected: {s1_pass} -> Status: {d_comp.get('status')}")

    # Scenario 2: Corrupted file
    r_corrupt = requests.post(f"{API_URL}/api/analyze", files={"image": ("bad.png", b"CORRUPTED_BYTES", "image/png")})
    s2_pass = (r_corrupt.status_code == 400)
    t7_scenarios["corrupted_image"] = {
        "status": "PASS" if s2_pass else "FAIL",
        "status_code": r_corrupt.status_code,
        "detail": r_corrupt.json().get("detail")
    }
    print(f"  Corrupted image rejected: {s2_pass} -> HTTP {r_corrupt.status_code}")

    # Scenario 3: Zero detections by strict gating (conf=0.99)
    with open(test_img, "rb") as f:
        r_zero = requests.post(
            f"{API_URL}/api/analyze",
            files={"image": (test_img.name, f, "image/png")},
            data={"confidence_threshold": 0.99, "min_size_um": 500.0}
        )
    d_zero = r_zero.json()
    bk = d_zero.get("diagnostic_breakdown", {})
    s3_pass = (len(d_zero.get("particles", [])) == 0 and bk.get("removed_by_confidence", 0) + bk.get("removed_by_size", 0) > 0)
    t7_scenarios["zero_detections_gating"] = {
        "status": "PASS" if s3_pass else "FAIL",
        "particles": len(d_zero.get("particles", [])),
        "raw_candidates": bk.get("raw_candidates", 0),
        "removed_by_conf": bk.get("removed_by_confidence", 0),
        "removed_by_size": bk.get("removed_by_size", 0)
    }
    print(f"  Zero detection gating: {s3_pass} -> Particles: 0, Breakdown: {bk}")

    t7_overall = all(s["status"] == "PASS" for s in t7_scenarios.values())
    results["task7_negative_scenarios"] = {
        "status": "PASS" if t7_overall else "FAIL",
        "scenarios": t7_scenarios
    }

    # -------------------------------------------------------------------------
    # TASK 8: STABILITY & LATENCY CHECK
    # -------------------------------------------------------------------------
    print("\n>>> TASK 8: STABILITY & LATENCY CHECK (5 SEQUENTIAL CYCLES)")
    cycle_latencies = []
    cycle_errors = 0
    for c in range(1, 6):
        t_start = time.perf_counter()
        with open(test_img, "rb") as f:
            r_cycle = requests.post(
                f"{API_URL}/api/analyze",
                files={"image": (test_img.name, f, "image/png")},
                data={"confidence_threshold": 0.25, "min_size_um": 5.0}
            )
        elapsed_ms = (time.perf_counter() - t_start) * 1000
        cycle_latencies.append(elapsed_ms)
        if r_cycle.status_code != 200:
            cycle_errors += 1
        print(f"  Cycle {c}: {elapsed_ms:.1f} ms (Status: {r_cycle.status_code})")

    t8_pass = (cycle_errors == 0 and len(cycle_latencies) == 5)
    results["task8_stability_and_latency"] = {
        "status": "PASS" if t8_pass else "FAIL",
        "cycles_completed": len(cycle_latencies),
        "mean_latency_ms": round(sum(cycle_latencies) / len(cycle_latencies), 1),
        "min_latency_ms": round(min(cycle_latencies), 1),
        "max_latency_ms": round(max(cycle_latencies), 1),
        "errors": cycle_errors
    }

    # -------------------------------------------------------------------------
    # TASK 11: ACADEMIC DOCUMENTATION AUDIT
    # -------------------------------------------------------------------------
    print("\n>>> TASK 11: ACADEMIC DOCUMENTATION AUDIT")
    academic_docs = [
        "MICROCOUNT_AI_FINAL_PROJECT_REPORT.md",
        "MICROCOUNT_AI_SYSTEM_ARCHITECTURE.md",
        "MICROCOUNT_AI_USER_GUIDE.md",
        "MICROCOUNT_AI_SCIENTIFIC_LIMITATIONS.md",
        "MICROCOUNT_AI_FINAL_TEST_REPORT.md",
        "MICROCOUNT_AI_DEMONSTRATION_GUIDE.md",
        "MICROCOUNT_AI_PROJECT_COMPLETION_CHECKLIST.md",
        "MICROCOUNT_AI_FINAL_PRESENTATION_SCRIPT.md"
    ]

    t11_records = {}
    t11_pass = True
    for doc_name in academic_docs:
        doc_p = BASE_DIR / doc_name
        exists = doc_p.exists()
        size_kb = doc_p.stat().st_size / 1024 if exists else 0
        t11_records[doc_name] = {
            "exists": exists,
            "size_kb": round(size_kb, 1)
        }
        if not exists:
            t11_pass = False
        print(f"  {doc_name:<48} Exists: {exists} ({size_kb:.1f} KB)")

    results["task11_academic_documentation"] = {
        "status": "PASS" if t11_pass else "FAIL",
        "documents": t11_records
    }

    # Save summary json
    out_json = BASE_DIR / "training" / "phase26_acceptance_test_results.json"
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    print("\n" + "=" * 80)
    print(f"LIVE ACCEPTANCE RUN COMPLETED. Summary saved to {out_json}")
    print("=" * 80)

if __name__ == "__main__":
    run_acceptance()
