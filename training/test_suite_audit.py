#!/usr/bin/env python3
"""
MicroCount AI - Automated End-to-End System Audit & Health Check Suite
Executes empirical tests across all endpoints, image formats, edge cases, and scientific validations.
"""

import os
import io
import json
import time
import urllib.request
import urllib.parse
from pathlib import Path
import numpy as np
import cv2

BASE_DIR = Path(__file__).resolve().parent.parent
API_BASE = "http://127.0.0.1:8000/api"

def make_multipart_request(url, fields, files):
    boundary = "----MicroCountBoundary" + str(int(time.time() * 1000))
    body = bytearray()

    for k, v in fields.items():
        body.extend(f"--{boundary}\r\n".encode("utf-8"))
        body.extend(f'Content-Disposition: form-data; name="{k}"\r\n\r\n'.encode("utf-8"))
        body.extend(f"{v}\r\n".encode("utf-8"))

    for field_name, (filename, file_bytes, mime_type) in files.items():
        body.extend(f"--{boundary}\r\n".encode("utf-8"))
        body.extend(f'Content-Disposition: form-data; name="{field_name}"; filename="{filename}"\r\n'.encode("utf-8"))
        body.extend(f"Content-Type: {mime_type}\r\n\r\n".encode("utf-8"))
        body.extend(file_bytes)
        body.extend(b"\r\n")

    body.extend(f"--{boundary}--\r\n".encode("utf-8"))

    req = urllib.request.Request(url, data=bytes(body), method="POST")
    req.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")
    return req

def run_audit():
    results = []

    print("\n=======================================================")
    print(" MICROCOUNT AI: COMPREHENSIVE TECHNICAL HEALTH CHECK")
    print("=======================================================\n")

    # TEST 1: Health endpoint
    try:
        t0 = time.perf_counter()
        with urllib.request.urlopen(f"{API_BASE}/health") as res:
            dt = (time.perf_counter() - t0) * 1000.0
            data = json.loads(res.read().decode())
            status = "PASS" if res.status == 200 and data.get("status") == "healthy" else "FAIL"
            results.append(("GET /api/health", status, f"HTTP {res.status}, {dt:.1f}ms, ONNX: {data.get('onnx_runtime_active')}"))
    except Exception as e:
        results.append(("GET /api/health", "FAIL", str(e)))

    # TEST 2: Model Info endpoint
    try:
        t0 = time.perf_counter()
        with urllib.request.urlopen(f"{API_BASE}/model-info") as res:
            dt = (time.perf_counter() - t0) * 1000.0
            data = json.loads(res.read().decode())
            status = "PASS" if res.status == 200 and "active_model" in data else "FAIL"
            results.append(("GET /api/model-info", status, f"HTTP {res.status}, {dt:.1f}ms, Model: {data.get('active_model')}"))
    except Exception as e:
        results.append(("GET /api/model-info", "FAIL", str(e)))

    # TEST 3: Supported PNG Upload with YOLO11 Neural Network
    test_img_path = BASE_DIR / "data" / "test" / "images" / "SMP_0024.png"
    if not test_img_path.exists():
        test_img_path = list((BASE_DIR / "data" / "test" / "images").glob("*.png"))[0]
    png_sample = cv2.imread(str(test_img_path))
    _, png_buf = cv2.imencode(".png", png_sample)
    try:
        t0 = time.perf_counter()
        req = make_multipart_request(
            f"{API_BASE}/analyze",
            {"calibration_um_per_px": "1.85", "confidence_threshold": "0.15", "engine": "neural_network"},
            {"image": ("SMP_0024.png", png_buf.tobytes(), "image/png")}
        )
        with urllib.request.urlopen(req) as res:
            dt = (time.perf_counter() - t0) * 1000.0
            data = json.loads(res.read().decode())
            n_parts = len(data.get("particles", []))
            method = data.get("detection_method", "")
            status = "PASS" if data.get("status") == "SUCCESS" and "YOLO" in method else "FAIL"
            results.append(("POST /api/analyze [YOLO11 Engine]", status, f"{dt:.1f}ms, Method: {method}, Particles: {n_parts}"))
            sample_aid = data.get("analysis_id")
    except Exception as e:
        results.append(("POST /api/analyze [YOLO11 Engine]", "FAIL", str(e)))
        sample_aid = None

    # TEST 3B: Supported Upload with OpenCV Morphometric Baseline
    try:
        t0 = time.perf_counter()
        req = make_multipart_request(
            f"{API_BASE}/analyze",
            {"calibration_um_per_px": "1.85", "engine": "opencv_baseline"},
            {"image": ("SMP_0024.png", png_buf.tobytes(), "image/png")}
        )
        with urllib.request.urlopen(req) as res:
            dt = (time.perf_counter() - t0) * 1000.0
            data = json.loads(res.read().decode())
            n_parts = len(data.get("particles", []))
            method = data.get("detection_method", "")
            status = "PASS" if data.get("status") == "SUCCESS" and "OpenCV" in method and n_parts > 0 else "FAIL"
            results.append(("POST /api/analyze [OpenCV Baseline]", status, f"{dt:.1f}ms, Method: {method}, Particles: {n_parts}"))
            if not sample_aid or n_parts > 0:
                sample_aid_with_particles = data.get("analysis_id")
            else:
                sample_aid_with_particles = sample_aid
    except Exception as e:
        results.append(("POST /api/analyze [OpenCV Baseline]", "FAIL", str(e)))
        sample_aid_with_particles = sample_aid

    # TEST 4: Supported JPG Upload
    _, jpg_buf = cv2.imencode(".jpg", png_sample, [cv2.IMWRITE_JPEG_QUALITY, 92])
    try:
        t0 = time.perf_counter()
        req = make_multipart_request(
            f"{API_BASE}/analyze",
            {"calibration_um_per_px": "1.85"},
            {"image": ("sample.jpg", jpg_buf.tobytes(), "image/jpeg")}
        )
        with urllib.request.urlopen(req) as res:
            dt = (time.perf_counter() - t0) * 1000.0
            data = json.loads(res.read().decode())
            status = "PASS" if data.get("status") == "SUCCESS" else "FAIL"
            results.append(("POST /api/analyze [JPEG]", status, f"{dt:.1f}ms, Status: {data.get('status')}"))
    except Exception as e:
        results.append(("POST /api/analyze [JPEG]", "FAIL", str(e)))

    # TEST 5: Supported TIFF Upload (Standard Laboratory Format)
    _, tiff_buf = cv2.imencode(".tiff", png_sample)
    try:
        t0 = time.perf_counter()
        req = make_multipart_request(
            f"{API_BASE}/analyze",
            {"calibration_um_per_px": "1.85"},
            {"image": ("microscopy.tiff", tiff_buf.tobytes(), "image/tiff")}
        )
        with urllib.request.urlopen(req) as res:
            dt = (time.perf_counter() - t0) * 1000.0
            data = json.loads(res.read().decode())
            status = "PASS" if data.get("status") == "SUCCESS" else "FAIL"
            results.append(("POST /api/analyze [TIFF]", status, f"{dt:.1f}ms, Status: {data.get('status')}"))
    except Exception as e:
        results.append(("POST /api/analyze [TIFF]", "FAIL", str(e)))

    # TEST 6: Blurry Image Rejection (Optical Safeguard)
    blurry_img = cv2.GaussianBlur(png_sample, (51, 51), 0)
    _, blurry_buf = cv2.imencode(".png", blurry_img)
    try:
        req = make_multipart_request(
            f"{API_BASE}/analyze",
            {},
            {"image": ("blurry_sample.png", blurry_buf.tobytes(), "image/png")}
        )
        with urllib.request.urlopen(req) as res:
            data = json.loads(res.read().decode())
            is_rejected = data.get("status") == "REJECTED"
            reason = data.get("rejection_reason", "")
            status = "PASS" if is_rejected and "blur" in reason.lower() else "FAIL"
            results.append(("Blurry Image Optical Rejection", status, f"Rejected: {is_rejected}, Reason: {reason[:45]}..."))
    except Exception as e:
        results.append(("Blurry Image Optical Rejection", "FAIL", str(e)))

    # TEST 7: Underexposed / Too Dark Rejection
    dark_img = np.full((600, 600, 3), 10, dtype=np.uint8)
    _, dark_buf = cv2.imencode(".png", dark_img)
    try:
        req = make_multipart_request(
            f"{API_BASE}/analyze",
            {},
            {"image": ("dark.png", dark_buf.tobytes(), "image/png")}
        )
        with urllib.request.urlopen(req) as res:
            data = json.loads(res.read().decode())
            is_rejected = data.get("status") == "REJECTED"
            status = "PASS" if is_rejected else "FAIL"
            results.append(("Underexposed Optical Rejection", status, f"Rejected: {is_rejected}, Reason: {data.get('rejection_reason', '')[:45]}..."))
    except Exception as e:
        results.append(("Underexposed Optical Rejection", "FAIL", str(e)))

    # TEST 8: Low Resolution Image Rejection (< 400x400)
    lowres_img = np.full((250, 250, 3), 150, dtype=np.uint8)
    _, lowres_buf = cv2.imencode(".png", lowres_img)
    try:
        req = make_multipart_request(
            f"{API_BASE}/analyze",
            {},
            {"image": ("lowres.png", lowres_buf.tobytes(), "image/png")}
        )
        with urllib.request.urlopen(req) as res:
            data = json.loads(res.read().decode())
            is_rejected = data.get("status") == "REJECTED"
            status = "PASS" if is_rejected else "FAIL"
            results.append(("Low-Resolution Rejection (<400px)", status, f"Rejected: {is_rejected}, Reason: {data.get('rejection_reason', '')[:45]}..."))
    except Exception as e:
        results.append(("Low-Resolution Rejection (<400px)", "FAIL", str(e)))

    # TEST 9: Empty / Corrupt 0-Byte File
    try:
        req = make_multipart_request(
            f"{API_BASE}/analyze",
            {},
            {"image": ("empty.png", b"", "image/png")}
        )
        try:
            with urllib.request.urlopen(req) as res:
                results.append(("Empty 0-Byte Upload Rejection", "FAIL", f"Unexpected status {res.status}"))
        except urllib.error.HTTPError as he:
            status = "PASS" if he.code == 400 else "FAIL"
            results.append(("Empty 0-Byte Upload Rejection", status, f"Safely caught HTTP {he.code} Error"))
    except Exception as e:
        results.append(("Empty 0-Byte Upload Rejection", "FAIL", str(e)))

    # TEST 10: Human-in-the-Loop Feedback Submission
    if sample_aid:
        try:
            fb_payload = json.dumps({
                "analysis_id": sample_aid,
                "particle_id": "pt_001",
                "action": "confirmed",
                "original_class": "Fibre",
                "verified_class": "Fibre",
                "notes": "Automated verification test"
            }).encode("utf-8")
            req = urllib.request.Request(f"{API_BASE}/feedback", data=fb_payload, method="POST")
            req.add_header("Content-Type", "application/json")
            with urllib.request.urlopen(req) as res:
                data = json.loads(res.read().decode())
                status = "PASS" if data.get("status") == "SUCCESS" else "FAIL"
                results.append(("POST /api/feedback", status, f"HTTP {res.status}, Record: {data.get('record', {}).get('review_id')}"))
        except Exception as e:
            results.append(("POST /api/feedback", "FAIL", str(e)))

    # TEST 11: History Endpoint
    try:
        with urllib.request.urlopen(f"{API_BASE}/history?limit=10") as res:
            data = json.loads(res.read().decode())
            hist_count = len(data.get("history", []))
            status = "PASS" if res.status == 200 and hist_count > 0 else "FAIL"
            results.append(("GET /api/history", status, f"HTTP {res.status}, Retrieved {hist_count} past analyses"))
    except Exception as e:
        results.append(("GET /api/history", "FAIL", str(e)))

    # TEST 12: CSV Report Export Endpoint
    target_aid = sample_aid_with_particles or sample_aid
    if target_aid:
        try:
            rep_payload = json.dumps({"analysis_id": target_aid, "format": "csv"}).encode("utf-8")
            req = urllib.request.Request(f"{API_BASE}/report", data=rep_payload, method="POST")
            req.add_header("Content-Type", "application/json")
            with urllib.request.urlopen(req) as res:
                content = res.read().decode()
                lines = content.strip().split("\n")
                status = "PASS" if "Particle_ID" in lines[0] and len(lines) > 1 else "FAIL"
                results.append(("POST /api/report [CSV]", status, f"HTTP {res.status}, Generated {len(lines)} CSV rows"))
        except Exception as e:
            results.append(("POST /api/report [CSV]", "FAIL", str(e)))

    # TEST 13: Model Rollback API Test
    try:
        rb_payload = json.dumps({"target_version": "1.1.0-trained"}).encode("utf-8")
        req = urllib.request.Request(f"{API_BASE}/model/rollback", data=rb_payload, method="POST")
        req.add_header("Content-Type", "application/json")
        with urllib.request.urlopen(req) as res:
            data = json.loads(res.read().decode())
            status = "PASS" if data.get("status") == "SUCCESS" and "1.1.0-trained" in str(data.get("active_version")) else "FAIL"
            results.append(("POST /api/model/rollback", status, f"HTTP {res.status}, Active: {data.get('active_version')}"))
    except Exception as e:
        results.append(("POST /api/model/rollback", "FAIL", str(e)))

    # Summary Display
    print(f"{'Test Feature':<38} {'Status':<10} {'Evidence & Output Details'}")
    print("-" * 92)
    for name, st, ev in results:
        print(f"{name:<38} {st:<10} {ev}")

    total_pass = sum(1 for _, st, _ in results if st == "PASS")
    print(f"\n[SUMMARY] {total_pass}/{len(results)} Empirical Tests Passed.\n")

if __name__ == "__main__":
    run_audit()
