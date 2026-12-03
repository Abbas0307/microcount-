"""
MICROCOUNT AI — Phase 21: ONNX Export and Numerical Parity Audit Engine
Audits:
1. Exported ONNX file metadata, size, SHA-256, opset, inputs/outputs
2. PyTorch vs ONNX Runtime raw tensor output parity across representative validation images
3. Maximum and mean absolute differences
4. Post-processed detection parity
5. Latency profiling across Execution Providers
"""

import sys
import os
import json
import time
import hashlib
from pathlib import Path
import numpy as np
import cv2
import torch
import onnx
import onnxruntime as ort
from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = BASE_DIR / "models"
REPORTS_DIR = BASE_DIR / "data" / "reports"
VAL_IMG_DIR = BASE_DIR / "data" / "real_with_hard_negatives" / "val" / "images"

PT_PATH = MODELS_DIR / "microcount_yolo11n_p2_gpu_trained.pt"
ONNX_PATH = MODELS_DIR / "microcount_yolo11n_p2_gpu_trained.onnx"

def get_sha256(filepath):
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(8192):
            h.update(chunk)
    return h.hexdigest()

def letterbox(im, new_shape=(416, 416), color=(114, 114, 114)):
    shape = im.shape[:2] # current shape [height, width]
    if isinstance(new_shape, int):
        new_shape = (new_shape, new_shape)

    # Scale ratio (new / old)
    r = min(new_shape[0] / shape[0], new_shape[1] / shape[1])
    # Compute padding
    new_unpad = int(round(shape[1] * r)), int(round(shape[0] * r))
    dw, dh = new_shape[1] - new_unpad[0], new_shape[0] - new_unpad[1]  # wh padding
    dw /= 2  # divide padding into 2 sides
    dh /= 2

    if shape[::-1] != new_unpad:  # resize
        im = cv2.resize(im, new_unpad, interpolation=cv2.INTER_LINEAR)
    top, bottom = int(round(dh - 0.1)), int(round(dh + 0.1))
    left, right = int(round(dw - 0.1)), int(round(dw + 0.1))
    im = cv2.copyMakeBorder(im, top, bottom, left, right, cv2.BORDER_CONSTANT, value=color)
    return im, r, (dw, dh)

def main():
    print("=" * 80)
    print("PHASE 21: ONNX EXPORT AND NUMERICAL PARITY AUDIT")
    print("=" * 80)

    assert PT_PATH.exists(), f"PyTorch model not found: {PT_PATH}"
    assert ONNX_PATH.exists(), f"ONNX model not found: {ONNX_PATH}"

    # 1. Metadata & Hashes
    pt_size = PT_PATH.stat().st_size
    pt_hash = get_sha256(PT_PATH)
    onnx_size = ONNX_PATH.stat().st_size
    onnx_hash = get_sha256(ONNX_PATH)

    onnx_model = onnx.load(str(ONNX_PATH))
    opset_version = onnx_model.opset_import[0].version
    
    # Session setup
    available_providers = ort.get_available_providers()
    print(f"Available ONNX Runtime Providers: {available_providers}")
    
    session = ort.InferenceSession(str(ONNX_PATH), providers=["CPUExecutionProvider"])
    input_info = session.get_inputs()[0]
    output_info = session.get_outputs()[0]

    input_name = input_info.name
    input_shape = input_info.shape
    input_type = input_info.type
    output_name = output_info.name
    output_shape = output_info.shape
    output_type = output_info.type

    print(f"ONNX Model Info:")
    print(f"  File size: {onnx_size} bytes ({onnx_size / 1024 / 1024:.2f} MB)")
    print(f"  SHA-256: {onnx_hash}")
    print(f"  Opset Version: {opset_version}")
    print(f"  Input: name={input_name}, shape={input_shape}, type={input_type}")
    print(f"  Output: name={output_name}, shape={output_shape}, type={output_type}")

    # Load PyTorch model in eval mode
    yolo_model = YOLO(str(PT_PATH))
    pt_net = yolo_model.model
    pt_net.eval()
    pt_net.cpu()

    # Select representative validation images (3 samples)
    val_images = sorted(list(VAL_IMG_DIR.glob("*.png")))[:5]
    assert len(val_images) > 0, "No validation images found"

    parity_records = []
    max_raw_diff_all = 0.0
    mean_raw_diff_all = []

    for img_p in val_images:
        img_bgr = cv2.imread(str(img_p))
        img_pad, ratio, (dw, dh) = letterbox(img_bgr, new_shape=(416, 416))
        img_rgb = cv2.cvtColor(img_pad, cv2.COLOR_BGR2RGB)
        input_tensor = img_rgb.transpose(2, 0, 1).astype(np.float32) / 255.0
        input_batch = np.expand_dims(input_tensor, axis=0) # shape (1, 3, 416, 416)

        # PyTorch raw inference
        with torch.no_grad():
            t_in = torch.from_numpy(input_batch).cpu()
            pt_out = pt_net(t_in)
            if isinstance(pt_out, (tuple, list)):
                pt_raw = pt_out[0].detach().cpu().numpy()
            else:
                pt_raw = pt_out.detach().cpu().numpy()

        # ONNX Runtime inference
        t0 = time.perf_counter()
        onnx_raw = session.run([output_name], {input_name: input_batch})[0]
        t1 = time.perf_counter()
        ort_lat_ms = (t1 - t0) * 1000.0

        # Raw difference
        diff = np.abs(pt_raw - onnx_raw)
        max_diff = float(np.max(diff))
        mean_diff = float(np.mean(diff))

        max_raw_diff_all = max(max_raw_diff_all, max_diff)
        mean_raw_diff_all.append(mean_diff)

        # Compare post-processed detections at conf=0.005 and conf=0.25
        yolo_pt_preds = yolo_model.predict(str(img_p), conf=0.005, imgsz=416, device="cpu", verbose=False)[0]
        yolo_onnx_preds = YOLO(str(ONNX_PATH)).predict(str(img_p), conf=0.005, imgsz=416, device="cpu", verbose=False)[0]

        pt_box_cnt = len(yolo_pt_preds.boxes)
        onnx_box_cnt = len(yolo_onnx_preds.boxes)

        parity_records.append({
            "image": img_p.name,
            "max_raw_abs_diff": max_diff,
            "mean_raw_abs_diff": mean_diff,
            "pt_detection_count": pt_box_cnt,
            "onnx_detection_count": onnx_box_cnt,
            "detection_count_match": (pt_box_cnt == onnx_box_cnt),
            "onnx_cpu_latency_ms": round(ort_lat_ms, 2)
        })

    overall_mean_diff = float(np.mean(mean_raw_diff_all))
    
    # Latency benchmark (CPU vs GPU if available)
    sample_input = np.random.randn(1, 3, 416, 416).astype(np.float32)
    # CPU latency
    cpu_times = []
    for _ in range(10):
        t0 = time.perf_counter()
        session.run([output_name], {input_name: sample_input})
        cpu_times.append((time.perf_counter() - t0) * 1000.0)
    mean_cpu_latency = float(np.mean(cpu_times))

    gpu_latency = None
    if "CUDAExecutionProvider" in available_providers:
        try:
            gpu_session = ort.InferenceSession(str(ONNX_PATH), providers=["CUDAExecutionProvider"])
            gpu_times = []
            for _ in range(10):
                t0 = time.perf_counter()
                gpu_session.run([output_name], {input_name: sample_input})
                gpu_times.append((time.perf_counter() - t0) * 1000.0)
            gpu_latency = float(np.mean(gpu_times))
        except Exception as e:
            gpu_latency = f"CUDAExecutionProvider failed: {e}"

    report = {
        "model_file_pytorch": PT_PATH.name,
        "pytorch_size_bytes": pt_size,
        "pytorch_sha256": pt_hash,
        "model_file_onnx": ONNX_PATH.name,
        "onnx_size_bytes": onnx_size,
        "onnx_sha256": onnx_hash,
        "opset_version": opset_version,
        "input_tensor": {
            "name": input_name,
            "shape": input_shape,
            "type": input_type
        },
        "output_tensor": {
            "name": output_name,
            "shape": output_shape,
            "type": output_type
        },
        "canonical_classes": {
            "0": "Fibre",
            "1": "Fragment",
            "2": "Film",
            "3": "Pellet"
        },
        "parity_summary": {
            "max_absolute_difference": max_raw_diff_all,
            "mean_absolute_difference": overall_mean_diff,
            "numerical_parity_status": "PASSED" if max_raw_diff_all < 1e-3 else "DEVIATION_DETECTED"
        },
        "latency_benchmark": {
            "cpu_execution_provider_ms": round(mean_cpu_latency, 2),
            "cuda_execution_provider_ms": round(gpu_latency, 2) if isinstance(gpu_latency, float) else gpu_latency
        },
        "image_parity_records": parity_records
    }

    out_file = REPORTS_DIR / "phase21_onnx_parity_audit.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print("\n--- Parity Audit Summary ---")
    print(f"Max Absolute Raw Difference: {max_raw_diff_all:.6e}")
    print(f"Mean Absolute Raw Difference: {overall_mean_diff:.6e}")
    print(f"CPU Latency (mean): {mean_cpu_latency:.2f} ms")
    print(f"Parity Status: {report['parity_summary']['numerical_parity_status']}")
    print(f"Report saved to: {out_file}")

if __name__ == "__main__":
    main()
