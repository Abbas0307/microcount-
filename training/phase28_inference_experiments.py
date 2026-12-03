"""
MicroCount AI — Phase 28 Controlled Inference Optimization Suite
Runs controlled experiments on the authoritative validation dataset (21 images: 14 real + 7 blanks):
Experiment 1: Input Resolution Sweep (416, 512, 640, 800)
Experiment 2: NMS IoU Sweep (0.30, 0.40, 0.45, 0.50, 0.60)
Experiment 3: Class-Aware vs Class-Agnostic NMS
Experiment 4: Optical Preprocessing (Raw vs CLAHE vs Gamma 0.8 vs Gamma 1.2 vs Unsharp Mask)
Experiment 5: Minimum Particle Area Filter (None, 16 px^2, 36 px^2, 64 px^2)
Experiment 6: Controlled 2x2 Tiled Inference vs Full-Image Inference
"""

import sys
import os
import json
import time
import math
import cv2
import numpy as np
from pathlib import Path
from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = BASE_DIR / "models"
DATA_DIR = BASE_DIR / "data"
VAL_IMG_DIR = DATA_DIR / "real_with_hard_negatives" / "val" / "images"
VAL_LBL_DIR = DATA_DIR / "real_with_hard_negatives" / "val" / "labels"
REPORTS_DIR = DATA_DIR / "reports" / "phase28_accuracy_optimization"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

CLASSES = ["Fibre", "Fragment", "Film", "Pellet"]

def box_iou(b1, b2):
    xA = max(b1[0], b2[0])
    yA = max(b1[1], b2[1])
    xB = min(b1[2], b2[2])
    yB = min(b1[3], b2[3])
    inter_w = max(0.0, xB - xA)
    inter_h = max(0.0, yB - yA)
    inter_area = inter_w * inter_h
    
    a1 = max(0.0, b1[2] - b1[0]) * max(0.0, b1[3] - b1[1])
    a2 = max(0.0, b2[2] - b2[0]) * max(0.0, b2[3] - b2[1])
    union = a1 + a2 - inter_area
    return inter_area / union if union > 0 else 0.0

def load_validation_dataset():
    images = sorted(list(VAL_IMG_DIR.glob("*.png")))
    dataset = []
    
    for img_p in images:
        img = cv2.imread(str(img_p))
        if img is None:
            continue
        h, w = img.shape[:2]
        is_blank = img_p.name.startswith("HN_")
        
        lbl_p = VAL_LBL_DIR / f"{img_p.stem}.txt"
        boxes = []
        if lbl_p.exists():
            content = lbl_p.read_text(encoding="utf-8").strip()
            if content:
                for line in content.splitlines():
                    parts = line.split()
                    if len(parts) >= 5:
                        cls_id = int(parts[0])
                        cx, cy, bw, bh = map(float, parts[1:5])
                        x1 = max(0.0, (cx - bw / 2.0) * w)
                        y1 = max(0.0, (cy - bh / 2.0) * h)
                        x2 = min(float(w), (cx + bw / 2.0) * w)
                        y2 = min(float(h), (cy + bh / 2.0) * h)
                        area = (x2 - x1) * (y2 - y1)
                        boxes.append({
                            "class": cls_id,
                            "box": [x1, y1, x2, y2],
                            "area": area,
                            "is_small": area < 1024.0
                        })
                        
        dataset.append({
            "path": img_p,
            "filename": img_p.name,
            "img_bgr": img,
            "width": w,
            "height": h,
            "is_blank": is_blank,
            "gt_boxes": boxes
        })
    return dataset

def evaluate_preds(dataset, preds_by_img, iou_thresh=0.50):
    total_tp = 0
    total_fp = 0
    total_fn = 0
    small_tp = 0
    small_fn = 0
    blank_fp = 0
    blank_img_count = 0
    count_errs = []
    
    for item, preds in zip(dataset, preds_by_img):
        gt_boxes = item["gt_boxes"]
        if item["is_blank"]:
            blank_img_count += 1
            blank_fp += len(preds)
            
        count_errs.append(abs(len(preds) - len(gt_boxes)))
        matched_gt = set()
        
        for p in preds:
            best_iou = 0.0
            best_idx = -1
            for g_idx, g in enumerate(gt_boxes):
                if g_idx not in matched_gt and g["class"] == p["class"]:
                    iou = box_iou(p["box"], g["box"])
                    if iou > best_iou:
                        best_iou = iou
                        best_idx = g_idx
            if best_iou >= iou_thresh:
                matched_gt.add(best_idx)
                total_tp += 1
                if gt_boxes[best_idx]["is_small"]:
                    small_tp += 1
            else:
                total_fp += 1
                
        for g_idx, g in enumerate(gt_boxes):
            if g_idx not in matched_gt:
                total_fn += 1
                if g["is_small"]:
                    small_fn += 1
                    
    prec = total_tp / (total_tp + total_fp) if (total_tp + total_fp) > 0 else 0.0
    rec = total_tp / (total_tp + total_fn) if (total_tp + total_fn) > 0 else 0.0
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) > 0 else 0.0
    s_rec = small_tp / (small_tp + small_fn) if (small_tp + small_fn) > 0 else 0.0
    mae = float(np.mean(count_errs))
    
    return {
        "tp": total_tp,
        "fp": total_fp,
        "fn": total_fn,
        "total_preds": sum(len(p) for p in preds_by_img),
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "f1": round(f1, 4),
        "small_recall": round(s_rec, 4),
        "blank_fps": blank_fp,
        "count_mae": round(mae, 2)
    }

def apply_clahe(img_bgr):
    lab = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    cl = clahe.apply(l)
    limg = cv2.merge((cl, a, b))
    return cv2.cvtColor(limg, cv2.COLOR_LAB2BGR)

def apply_gamma(img_bgr, gamma=1.0):
    invGamma = 1.0 / gamma
    table = np.array([((i / 255.0) ** invGamma) * 255 for i in np.arange(0, 256)]).astype("uint8")
    return cv2.LUT(img_bgr, table)

def apply_unsharp_mask(img_bgr):
    gaussian = cv2.GaussianBlur(img_bgr, (0, 0), 2.0)
    return cv2.addWeighted(img_bgr, 1.5, gaussian, -0.5, 0)

def run_tiled_inference(model, item, conf=0.05, imgsz=416, overlap=0.20):
    img = item["img_bgr"]
    h, w = img.shape[:2]
    
    # 2x2 grid with overlap
    tile_w = int(w * (1.0 + overlap) / 2.0)
    tile_h = int(h * (1.0 + overlap) / 2.0)
    
    x_starts = [0, w - tile_w]
    y_starts = [0, h - tile_h]
    
    all_tile_preds = []
    
    for ys in y_starts:
        for xs in x_starts:
            tile = img[ys:ys+tile_h, xs:xs+tile_w]
            res = model.predict(source=tile, conf=conf, imgsz=imgsz, agnostic_nms=True, verbose=False)[0]
            if res.boxes is not None:
                for b in res.boxes:
                    t_box = b.xyxy[0].cpu().numpy().tolist()
                    # Re-project to global image coordinates
                    gx1 = t_box[0] + xs
                    gy1 = t_box[1] + ys
                    gx2 = t_box[2] + xs
                    gy2 = t_box[3] + ys
                    all_tile_preds.append({
                        "class": int(b.cls[0].cpu().numpy()),
                        "conf": float(b.conf[0].cpu().numpy()),
                        "box": [gx1, gy1, gx2, gy2]
                    })
                    
    # Cross-tile NMS merging
    all_tile_preds.sort(key=lambda x: x["conf"], reverse=True)
    kept = []
    for p in all_tile_preds:
        suppress = False
        for k in kept:
            if p["class"] == k["class"]:
                if box_iou(p["box"], k["box"]) > 0.40:
                    suppress = True
                    break
        if not suppress:
            kept.append(p)
    return kept

def run_experiments():
    print("=" * 80)
    print("MICROCOUNT AI — PHASE 28 CONTROLLED INFERENCE EXPERIMENTS")
    print("=" * 80)
    
    dataset = load_validation_dataset()
    print(f"Validation dataset: {len(dataset)} images loaded.")
    
    # We evaluate on Candidate v3 and YOLO11n-P2 GPU
    target_models = [
        ("Candidate v3", MODELS_DIR / "microcount_yolo_real_v3_robust.pt", 0.05),
        ("P2 GPU Checkpoint", MODELS_DIR / "microcount_yolo11n_p2_gpu_trained.pt", 0.20)
    ]
    
    exp_report = {}
    
    for m_label, m_path, op_conf in target_models:
        if not m_path.exists():
            continue
        print(f"\n--- Model: {m_label} (Operating conf={op_conf}) ---")
        model = YOLO(str(m_path))
        m_results = {}
        
        # 1. Input Resolution Sweep
        print("\n1. Resolution Sweep:")
        res_sweep = {}
        for sz in [416, 512, 640, 800]:
            preds_by_img = []
            t0 = time.perf_counter()
            for item in dataset:
                res = model.predict(source=str(item["path"]), conf=op_conf, imgsz=sz, agnostic_nms=True, verbose=False)[0]
                preds = []
                if res.boxes is not None:
                    for b in res.boxes:
                        preds.append({
                            "class": int(b.cls[0].cpu().numpy()),
                            "conf": float(b.conf[0].cpu().numpy()),
                            "box": b.xyxy[0].cpu().numpy().tolist()
                        })
                preds_by_img.append(preds)
            lat = (time.perf_counter() - t0) / len(dataset) * 1000.0
            ev = evaluate_preds(dataset, preds_by_img)
            ev["latency_ms"] = round(lat, 1)
            res_sweep[f"imgsz_{sz}"] = ev
            print(f"  imgsz={sz}: TP={ev['tp']}, FP={ev['fp']}, FN={ev['fn']} | P={ev['precision']*100:.1f}%, R={ev['recall']*100:.1f}%, F1={ev['f1']:.4f} | Blank FP={ev['blank_fps']}, Latency={ev['latency_ms']}ms")
        m_results["resolution_sweep"] = res_sweep
        
        # 2. NMS IoU Sweep
        print("\n2. NMS IoU Sweep (imgsz=416):")
        iou_sweep = {}
        for iou_val in [0.30, 0.40, 0.45, 0.50, 0.60]:
            preds_by_img = []
            for item in dataset:
                res = model.predict(source=str(item["path"]), conf=op_conf, imgsz=416, iou=iou_val, agnostic_nms=True, verbose=False)[0]
                preds = []
                if res.boxes is not None:
                    for b in res.boxes:
                        preds.append({
                            "class": int(b.cls[0].cpu().numpy()),
                            "conf": float(b.conf[0].cpu().numpy()),
                            "box": b.xyxy[0].cpu().numpy().tolist()
                        })
                preds_by_img.append(preds)
            ev = evaluate_preds(dataset, preds_by_img)
            iou_sweep[f"iou_{iou_val}"] = ev
            print(f"  iou={iou_val}: TP={ev['tp']}, FP={ev['fp']}, FN={ev['fn']} | P={ev['precision']*100:.1f}%, R={ev['recall']*100:.1f}%, F1={ev['f1']:.4f} | Blank FP={ev['blank_fps']}")
        m_results["nms_iou_sweep"] = iou_sweep
        
        # 3. Class-Agnostic vs Class-Aware NMS
        print("\n3. Class NMS Mode:")
        class_nms = {}
        for agnostic in [True, False]:
            preds_by_img = []
            for item in dataset:
                res = model.predict(source=str(item["path"]), conf=op_conf, imgsz=416, iou=0.45, agnostic_nms=agnostic, verbose=False)[0]
                preds = []
                if res.boxes is not None:
                    for b in res.boxes:
                        preds.append({
                            "class": int(b.cls[0].cpu().numpy()),
                            "conf": float(b.conf[0].cpu().numpy()),
                            "box": b.xyxy[0].cpu().numpy().tolist()
                        })
                preds_by_img.append(preds)
            ev = evaluate_preds(dataset, preds_by_img)
            mode = "Agnostic" if agnostic else "Class-Aware"
            class_nms[mode] = ev
            print(f"  {mode}: TP={ev['tp']}, FP={ev['fp']}, FN={ev['fn']} | P={ev['precision']*100:.1f}%, R={ev['recall']*100:.1f}%, F1={ev['f1']:.4f} | Blank FP={ev['blank_fps']}")
        m_results["class_nms_mode"] = class_nms
        
        # 4. Optical Preprocessing
        print("\n4. Optical Contrast Preprocessing:")
        preproc = {}
        for p_name, p_fn in [
            ("Raw RGB", lambda x: x),
            ("CLAHE", apply_clahe),
            ("Gamma 0.8 (Darken)", lambda x: apply_gamma(x, 0.8)),
            ("Gamma 1.2 (Brighten)", lambda x: apply_gamma(x, 1.2)),
            ("Unsharp Mask", apply_unsharp_mask)
        ]:
            preds_by_img = []
            for item in dataset:
                proc_img = p_fn(item["img_bgr"])
                res = model.predict(source=proc_img, conf=op_conf, imgsz=416, agnostic_nms=True, verbose=False)[0]
                preds = []
                if res.boxes is not None:
                    for b in res.boxes:
                        preds.append({
                            "class": int(b.cls[0].cpu().numpy()),
                            "conf": float(b.conf[0].cpu().numpy()),
                            "box": b.xyxy[0].cpu().numpy().tolist()
                        })
                preds_by_img.append(preds)
            ev = evaluate_preds(dataset, preds_by_img)
            preproc[p_name] = ev
            print(f"  {p_name}: TP={ev['tp']}, FP={ev['fp']}, FN={ev['fn']} | P={ev['precision']*100:.1f}%, R={ev['recall']*100:.1f}%, F1={ev['f1']:.4f} | Blank FP={ev['blank_fps']}")
        m_results["optical_preprocessing"] = preproc
        
        # 5. Minimum Particle Area Filtering
        print("\n5. Minimum Particle Area Filter:")
        size_filt = {}
        for min_px2 in [0, 16, 36, 64, 100]:
            preds_by_img = []
            for item in dataset:
                res = model.predict(source=str(item["path"]), conf=op_conf, imgsz=416, agnostic_nms=True, verbose=False)[0]
                preds = []
                if res.boxes is not None:
                    for b in res.boxes:
                        xyxy = b.xyxy[0].cpu().numpy().tolist()
                        area = (xyxy[2] - xyxy[0]) * (xyxy[3] - xyxy[1])
                        if area >= min_px2:
                            preds.append({
                                "class": int(b.cls[0].cpu().numpy()),
                                "conf": float(b.conf[0].cpu().numpy()),
                                "box": xyxy
                            })
                preds_by_img.append(preds)
            ev = evaluate_preds(dataset, preds_by_img)
            size_filt[f"min_area_{min_px2}px2"] = ev
            print(f"  Min Area >= {min_px2:3d} px^2: TP={ev['tp']}, FP={ev['fp']}, FN={ev['fn']} | P={ev['precision']*100:.1f}%, R={ev['recall']*100:.1f}%, F1={ev['f1']:.4f} | Blank FP={ev['blank_fps']}")
        m_results["size_filter"] = size_filt
        
        # 6. Tiled Inference vs Full-Image
        print("\n6. Controlled 2x2 Tiled Inference (20% overlap, cross-tile NMS):")
        tiled_preds = []
        t0 = time.perf_counter()
        for item in dataset:
            p_tiled = run_tiled_inference(model, item, conf=op_conf, imgsz=416, overlap=0.20)
            tiled_preds.append(p_tiled)
        tiled_lat = (time.perf_counter() - t0) / len(dataset) * 1000.0
        ev_tiled = evaluate_preds(dataset, tiled_preds)
        ev_tiled["latency_ms"] = round(tiled_lat, 1)
        m_results["tiled_inference"] = ev_tiled
        print(f"  2x2 Tiled: TP={ev_tiled['tp']}, FP={ev_tiled['fp']}, FN={ev_tiled['fn']} | P={ev_tiled['precision']*100:.1f}%, R={ev_tiled['recall']*100:.1f}%, F1={ev_tiled['f1']:.4f} | Blank FP={ev_tiled['blank_fps']}, Latency={ev_tiled['latency_ms']}ms")
        
        exp_report[m_label] = m_results
        
    out_file = REPORTS_DIR / "phase28_inference_experiments_results.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(exp_report, f, indent=2)
    print(f"\nAll inference experiments saved to: {out_file}")

if __name__ == "__main__":
    run_experiments()
