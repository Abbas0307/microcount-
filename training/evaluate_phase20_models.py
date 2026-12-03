"""
MicroCount AI — Phase 20 Independent Model Evaluation Suite
Compares:
1. Production Demonstration Baseline (models/microcount_yolo_trained.pt)
2. Candidate v3 Locked Reference Standard (models/microcount_yolo_real_v3_robust.pt)
3. Model B Hard-Negative High-Recall Standard (models/microcount_yolo_hard_negative.pt)
4. Local RTX 4050 Trained YOLO11n-P2 (models/microcount_yolo11n_p2_gpu_trained.pt)
Across the authoritative 14 locked test images (655 total ground truth particles).
"""

import sys
import json
import math
from pathlib import Path
from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = BASE_DIR / "models"
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = DATA_DIR / "reports"
TEST_IMG_DIR = DATA_DIR / "real_with_hard_negatives" / "test" / "images"
TEST_LBL_DIR = DATA_DIR / "real_with_hard_negatives" / "test" / "labels"

def box_iou(b1, b2):
    # b1, b2: [xmin, ymin, xmax, ymax]
    x1 = max(b1[0], b2[0])
    y1 = max(b1[1], b2[1])
    x2 = min(b1[2], b2[2])
    y2 = min(b1[3], b2[3])
    inter = max(0, x2 - x1) * max(0, y2 - y1)
    a1 = (b1[2] - b1[0]) * (b1[3] - b1[1])
    a2 = (b2[2] - b2[0]) * (b2[3] - b2[1])
    union = a1 + a2 - inter
    return inter / union if union > 0 else 0.0

def load_ground_truth():
    gt_by_image = {}
    total_gt = 0
    for img_p in sorted(TEST_IMG_DIR.glob("*.png")):
        lbl_p = TEST_LBL_DIR / f"{img_p.stem}.txt"
        boxes = []
        if lbl_p.exists():
            for line in lbl_p.read_text(encoding="utf-8").splitlines():
                parts = line.strip().split()
                if not parts:
                    continue
                cls_id = int(parts[0])
                xc, yc, w, h = map(float, parts[1:5])
                boxes.append({
                    "class": cls_id,
                    "box_norm": [xc - w/2, yc - h/2, xc + w/2, yc + h/2]
                })
        gt_by_image[img_p.name] = boxes
        total_gt += len(boxes)
    return gt_by_image, total_gt

def evaluate_model(model_path, conf_thresh=0.005, iou_thresh=0.5):
    p = Path(model_path)
    if not p.exists():
        return None

    model = YOLO(str(p))
    gt_by_image, total_gt = load_ground_truth()

    per_image_results = []
    total_tp = 0
    total_fp = 0
    total_fn = 0
    total_pred = 0

    abs_errors = []
    sq_errors = []
    signed_errors = []

    for img_p in sorted(TEST_IMG_DIR.glob("*.png")):
        gt_boxes = gt_by_image.get(img_p.name, [])
        gt_matched = [False] * len(gt_boxes)

        res = model.predict(
            str(img_p),
            conf=conf_thresh,
            iou=iou_thresh,
            imgsz=416,
            device="cpu", # CPU evaluation for exact reproducibility
            verbose=False
        )[0]

        pred_boxes = []
        if res.boxes is not None and len(res.boxes) > 0:
            orig_h, orig_w = res.orig_shape
            for b in res.boxes:
                xyxy = b.xyxy[0].tolist()
                norm_box = [xyxy[0]/orig_w, xyxy[1]/orig_h, xyxy[2]/orig_w, xyxy[3]/orig_h]
                pred_boxes.append({
                    "class": int(b.cls[0].item()),
                    "conf": float(b.conf[0].item()),
                    "box_norm": norm_box
                })

        # Match preds to GT (greedy by IoU >= 0.5)
        img_tp = 0
        img_fp = 0
        for pb in pred_boxes:
            best_iou = 0.0
            best_idx = -1
            for g_idx, gb in enumerate(gt_boxes):
                if not gt_matched[g_idx]:
                    iou = box_iou(pb["box_norm"], gb["box_norm"])
                    if iou > best_iou:
                        best_iou = iou
                        best_idx = g_idx
            if best_iou >= 0.5 and best_idx >= 0:
                gt_matched[best_idx] = True
                img_tp += 1
            else:
                img_fp += 1

        img_fn = len(gt_boxes) - img_tp
        pred_cnt = len(pred_boxes)
        gt_cnt = len(gt_boxes)

        total_tp += img_tp
        total_fp += img_fp
        total_fn += img_fn
        total_pred += pred_cnt

        err = pred_cnt - gt_cnt
        signed_errors.append(err)
        abs_errors.append(abs(err))
        sq_errors.append(err ** 2)

        per_image_results.append({
            "image": img_p.name,
            "ground_truth": gt_cnt,
            "predicted": pred_cnt,
            "tp": img_tp,
            "fp": img_fp,
            "fn": img_fn,
            "signed_error": err,
            "abs_error": abs(err),
            "sq_error": err ** 2
        })

    precision = (total_tp / (total_tp + total_fp)) * 100 if (total_tp + total_fp) > 0 else 0.0
    recall = (total_tp / (total_tp + total_fn)) * 100 if (total_tp + total_fn) > 0 else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0
    mae = sum(abs_errors) / len(abs_errors)
    rmse = math.sqrt(sum(sq_errors) / len(sq_errors))
    bias = sum(signed_errors) / len(signed_errors)

    return {
        "model_file": p.name,
        "confidence_threshold": conf_thresh,
        "total_ground_truth": total_gt,
        "total_predictions": total_pred,
        "tp": total_tp,
        "fp": total_fp,
        "fn": total_fn,
        "precision": round(precision, 2),
        "recall": round(recall, 2),
        "f1": round(f1, 2),
        "count_mae": round(mae, 2),
        "count_rmse": round(rmse, 2),
        "signed_bias": round(bias, 2),
        "per_image_results": per_image_results
    }

def main():
    models_to_eval = [
        ("Production Baseline", MODELS_DIR / "microcount_yolo_trained.pt", 0.005),
        ("Candidate v3 Reference", MODELS_DIR / "microcount_yolo_real_v3_robust.pt", 0.005),
        ("Candidate v3 Calibrated", MODELS_DIR / "microcount_yolo_real_v3_robust.pt", 0.040),
        ("Model B Hard-Neg", MODELS_DIR / "microcount_yolo_hard_negative.pt", 0.005),
        ("Model B Calibrated", MODELS_DIR / "microcount_yolo_hard_negative.pt", 0.020),
        ("Local RTX 4050 P2", MODELS_DIR / "microcount_yolo11n_p2_gpu_trained.pt", 0.005),
    ]

    all_results = {}
    for name, path, conf in models_to_eval:
        res = evaluate_model(path, conf_thresh=conf)
        if res:
            all_results[name] = res
            print(f"[{name}] conf={conf}: P={res['precision']}%, R={res['recall']}%, MAE={res['count_mae']}, RMSE={res['count_rmse']}")
        else:
            print(f"[{name}] File not found at {path} (skipping)")

    out_file = REPORTS_DIR / "phase20_model_evaluations.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(all_results, f, indent=2)
    print(f"\nSaved evaluation results to: {out_file}")

if __name__ == "__main__":
    main()
