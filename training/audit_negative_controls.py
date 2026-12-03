import cv2
import json
from pathlib import Path
from ultralytics import YOLO

BASE_DIR = Path(".")
VAL_IMG_DIR = BASE_DIR / "data" / "real_with_hard_negatives" / "val" / "images"

blank_imgs = sorted([p for p in VAL_IMG_DIR.glob("*.png") if p.name.startswith("HN_")])

print("=" * 80)
print("TASK 5: NEGATIVE CONTROL AUDIT")
print("=" * 80)
print(f"Number of negative control images in validation split: {len(blank_imgs)}")

total_pixels = 0
for p in blank_imgs:
    img = cv2.imread(str(p))
    h, w = img.shape[:2]
    px = h * w
    total_pixels += px
    print(f"  {p.name}: {w}x{h} px ({px:,} pixels, {px/1e6:.3f} MP)")

total_mp = total_pixels / 1e6
print(f"\nTotal Analyzed Negative Control Area: {total_pixels:,} pixels = {total_mp:.4f} Megapixels")

models_to_test = [
    ("Synthetic Baseline v1", "models/microcount_yolo_trained.pt", 0.25),
    ("Candidate v3", "models/microcount_yolo_real_v3_robust.pt", 0.05),
    ("Model B", "models/microcount_yolo_hard_negative.pt", 0.01),
    ("YOLO11n-P2 GPU", "models/microcount_yolo11n_p2_gpu_trained.pt", 0.20),
    ("YOLO11n-P2 GPU", "models/microcount_yolo11n_p2_gpu_trained.pt", 0.05),
]

for label, m_path, conf in models_to_test:
    model = YOLO(m_path)
    fps = 0
    per_img_fps = []
    for p in blank_imgs:
        res = model.predict(source=str(p), conf=conf, imgsz=416, agnostic_nms=True, verbose=False)[0]
        n_fp = len(res.boxes) if res.boxes is not None else 0
        fps += n_fp
        per_img_fps.append(n_fp)
    mean_fp = fps / len(blank_imgs)
    fp_per_mp = fps / total_mp
    print(f"\n{label} @ Conf = {conf}:")
    print(f"  Total False Positives: {fps}")
    print(f"  Mean FP / image:       {mean_fp:.2f}")
    print(f"  False Positives / MP:  {fp_per_mp:.2f} FP/MP")
    print(f"  Per-image breakdown:   {per_img_fps}")
