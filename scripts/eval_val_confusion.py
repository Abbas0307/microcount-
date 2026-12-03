import os
import glob
import torch
import numpy as np
from ultralytics import YOLO

MODEL_PATH = "models/microcount_yolo_real_v3_robust.pt"
VAL_IMG_DIR = "data/real/split/val/images"
VAL_LBL_DIR = "data/real/split/val/labels"

CLASS_NAMES = ["Fibre", "Fragment", "Film", "Pellet"]

def box_iou(box1, box2):
    # box format: [x1, y1, x2, y2]
    xA = max(box1[0], box2[0])
    yA = max(box1[1], box2[1])
    xB = min(box1[2], box2[2])
    yB = min(box1[3], box2[3])
    inter = max(0.0, xB - xA) * max(0.0, yB - yA)
    area1 = (box1[2] - box1[0]) * (box1[3] - box1[1])
    area2 = (box2[2] - box2[0]) * (box2[3] - box2[1])
    union = area1 + area2 - inter
    return inter / max(1e-6, union)

model = YOLO(MODEL_PATH)
val_images = sorted(glob.glob(os.path.join(VAL_IMG_DIR, "*.png")))

gt_total = 0
pred_total = 0

# Confusion matrix: rows = GT class, cols = Pred class
# Class 0: Fibre, 1: Fragment, 2: Film, 3: Pellet, 4: Background (FN or FP)
confusion = np.zeros((5, 5), dtype=int)

for img_path in val_images:
    base = os.path.splitext(os.path.basename(img_path))[0]
    lbl_path = os.path.join(VAL_LBL_DIR, base + ".txt")
    
    # Read GT
    gts = []
    if os.path.exists(lbl_path):
        lines = open(lbl_path).read().strip().splitlines()
        import cv2
        im = cv2.imread(img_path)
        h, w = im.shape[:2]
        for l in lines:
            if not l.strip(): continue
            parts = l.strip().split()
            c = int(parts[0])
            cx, cy, bw, bh = [float(x) for x in parts[1:5]]
            x1 = (cx - bw/2) * w
            y1 = (cy - bh/2) * h
            x2 = (cx + bw/2) * w
            y2 = (cy + bh/2) * h
            gts.append({"cls": c, "box": [x1, y1, x2, y2], "matched": False})
    
    gt_total += len(gts)
    
    # Predict
    res = model.predict(img_path, conf=0.05, imgsz=416, iou=0.40, agnostic_nms=True, device="cpu", verbose=False)[0]
    preds = []
    for b in res.boxes:
        xyxy = b.xyxy[0].tolist()
        c = int(b.cls[0])
        conf = float(b.conf[0])
        preds.append({"cls": c, "conf": conf, "box": xyxy, "matched": False})
    
    pred_total += len(preds)
    
    # Match predictions to GT (IoU >= 0.50)
    for p in preds:
        best_iou = 0.0
        best_gt = None
        for gt in gts:
            if gt["matched"]: continue
            iou = box_iou(p["box"], gt["box"])
            if iou > best_iou:
                best_iou = iou
                best_gt = gt
        if best_iou >= 0.50 and best_gt is not None:
            best_gt["matched"] = True
            p["matched"] = True
            confusion[best_gt["cls"], p["cls"]] += 1
        else:
            # False Positive (GT = Background = 4)
            confusion[4, p["cls"]] += 1

    # Unmatched GTs are False Negatives (Pred = Background = 4)
    for gt in gts:
        if not gt["matched"]:
            confusion[gt["cls"], 4] += 1

print("=== CANDIDATE v3 VALIDATION CONFUSION MATRIX (IoU 0.50) ===")
print(f"Total Validation Images: {len(val_images)}")
print(f"Total Ground Truth: {gt_total}")
print(f"Total Predictions: {pred_total}")
print("\nConfusion Matrix (Rows: Ground Truth, Columns: Prediction):")
header = ["Fibre", "Fragment", "Film", "Pellet", "Background(FN)"]
print(f"{'GT \\ Pred':<16} | " + " | ".join(f"{h:<14}" for h in header))
print("-" * 95)
for i, row_name in enumerate(["Fibre", "Fragment", "Film", "Pellet", "Background(FP)"]):
    row_str = " | ".join(f"{confusion[i, j]:<14}" for j in range(5))
    print(f"{row_name:<16} | {row_str}")

tp = sum(confusion[i, i] for i in range(4))
fp = sum(confusion[4, j] for j in range(4))
fn = sum(confusion[i, 4] for i in range(4))
prec = tp / max(1, (tp + fp))
rec = tp / max(1, (tp + fn))
f1 = 2 * prec * rec / max(1e-6, (prec + rec))
print(f"\nAggregate Class-Aware Metrics:")
print(f"  True Positives (Correct Class & Box): {tp}")
print(f"  False Positives (Hallucinations): {fp}")
print(f"  False Negatives (Missed Particles): {fn}")
print(f"  Precision: {prec*100:.2f}%")
print(f"  Recall: {rec*100:.2f}%")
print(f"  F1 Score: {f1:.3f}")
