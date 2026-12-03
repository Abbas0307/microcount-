import cv2
import json
from pathlib import Path
from ultralytics import YOLO

BASE_DIR = Path(".")
VAL_IMG_DIR = BASE_DIR / "data" / "real_with_hard_negatives" / "val" / "images"
VAL_LBL_DIR = BASE_DIR / "data" / "real_with_hard_negatives" / "val" / "labels"
P2_PATH = BASE_DIR / "models" / "microcount_yolo11n_p2_gpu_trained.pt"

def box_iou(b1, b2):
    xA = max(b1[0], b2[0])
    yA = max(b1[1], b2[1])
    xB = min(b1[2], b2[2])
    yB = min(b1[3], b2[3])
    inter_w = max(0.0, xB - xA)
    inter_h = max(0.0, yB - yA)
    inter_area = inter_w * inter_h
    a1 = (b1[2] - b1[0]) * (b1[3] - b1[1])
    a2 = (b2[2] - b2[0]) * (b2[3] - b2[1])
    union = a1 + a2 - inter_area
    return inter_area / union if union > 0 else 0.0

model = YOLO(str(P2_PATH))

# Evaluate at conf=0.05
small_gt_total = 0
small_gt_detected = 0
large_gt_total = 0
large_gt_detected = 0

all_small_particles = []

for img_p in sorted(VAL_IMG_DIR.glob("*.png")):
    img = cv2.imread(str(img_p))
    h, w = img.shape[:2]
    lbl_p = VAL_LBL_DIR / f"{img_p.stem}.txt"
    gt_boxes = []
    if lbl_p.exists():
        for line in lbl_p.read_text().splitlines():
            parts = line.split()
            if len(parts) >= 5:
                c = int(parts[0])
                cx, cy, bw, bh = map(float, parts[1:5])
                x1, y1 = (cx - bw/2.0)*w, (cy - bh/2.0)*h
                x2, y2 = (cx + bw/2.0)*w, (cy + bh/2.0)*h
                area = (x2 - x1) * (y2 - y1)
                is_small = area < 1024.0 # Definition: bounding box area < 1024 px^2 (equivalent to 32x32 px)
                gt_boxes.append({
                    "class": c,
                    "box": [x1, y1, x2, y2],
                    "area": area,
                    "max_dim": max(x2 - x1, y2 - y1),
                    "is_small": is_small
                })
                if is_small:
                    small_gt_total += 1
                else:
                    large_gt_total += 1

    res = model.predict(source=str(img_p), conf=0.05, imgsz=416, agnostic_nms=True, verbose=False)[0]
    preds = []
    if res.boxes is not None:
        for b in res.boxes:
            preds.append({
                "class": int(b.cls[0].cpu().numpy()),
                "conf": float(b.conf[0].cpu().numpy()),
                "box": b.xyxy[0].cpu().numpy().tolist()
            })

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
        if best_iou >= 0.50:
            matched_gt.add(best_idx)
            if gt_boxes[best_idx]["is_small"]:
                small_gt_detected += 1
            else:
                large_gt_detected += 1

print("=" * 80)
print("TASK 4: VERIFICATION OF SMALL-PARTICLE DETECTION")
print("=" * 80)
print(f"Definition of small particle: Bounding box pixel area < 1024.0 px^2 (box dimension equivalent to < 32x32 px)")
print(f"Total Ground Truth Particles in Validation Split: {small_gt_total + large_gt_total}")
print(f"Total Small Ground Truth Particles: {small_gt_total}")
print(f"Small Particles Correctly Detected (IoU >= 0.50, same class): {small_gt_detected}")
print(f"Small-Particle Recall at conf=0.05: {small_gt_detected} / {small_gt_total} = {small_gt_detected / small_gt_total * 100:.2f}%")
print(f"Total Large Ground Truth Particles: {large_gt_total}")
print(f"Large Particles Correctly Detected: {large_gt_detected}")
print(f"Large-Particle Recall at conf=0.05: {large_gt_detected} / {large_gt_total} = {large_gt_detected / large_gt_total * 100:.2f}%")
