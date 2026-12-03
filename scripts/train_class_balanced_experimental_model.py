"""
MicroCount AI — Experimental Class-Balanced YOLO Training Engine (Approach A)
Creates an oversampled/balanced training dataset emphasizing minority classes (Fibre & Film),
includes hard-negative blank membranes, and trains an experimental YOLO model.
CRITICAL GOVERNANCE:
- Never touches or overwrites existing frozen checkpoints.
- Never touches or leaks the locked test split.
- Uses fixed random seed (42) for reproducibility.
"""

import os
import shutil
import glob
import cv2
import numpy as np
from pathlib import Path
from ultralytics import YOLO

BASE_DIR = Path.cwd()
SRC_TRAIN_IMG = BASE_DIR / "data" / "real_with_hard_negatives" / "train" / "images"
SRC_TRAIN_LBL = BASE_DIR / "data" / "real_with_hard_negatives" / "train" / "labels"

EXP_DATA_DIR = BASE_DIR / "data" / "exp_class_balanced"
EXP_TRAIN_IMG = EXP_DATA_DIR / "train" / "images"
EXP_TRAIN_LBL = EXP_DATA_DIR / "train" / "labels"
EXP_VAL_IMG = EXP_DATA_DIR / "val" / "images"
EXP_VAL_LBL = EXP_DATA_DIR / "val" / "labels"

for d in [EXP_TRAIN_IMG, EXP_TRAIN_LBL, EXP_VAL_IMG, EXP_VAL_LBL]:
    d.mkdir(parents=True, exist_ok=True)

# 1. Copy validation data exactly as is (from real_with_hard_negatives)
val_src_img = BASE_DIR / "data" / "real_with_hard_negatives" / "val" / "images"
val_src_lbl = BASE_DIR / "data" / "real_with_hard_negatives" / "val" / "labels"
for f in val_src_img.glob("*.*"):
    shutil.copy2(f, EXP_VAL_IMG / f.name)
for f in val_src_lbl.glob("*.*"):
    shutil.copy2(f, EXP_VAL_LBL / f.name)

print(f"Copied {len(list(EXP_VAL_IMG.glob('*.*')))} validation images.")

# 2. Ingest base training images and oversample minority class images
base_imgs = sorted(list(SRC_TRAIN_IMG.glob("*.png")))
print(f"Base training images: {len(base_imgs)}")

oversampled_counts = {0: 0, 1: 0, 2: 0, 3: 0}
total_train_imgs = 0

for img_path in base_imgs:
    lbl_path = SRC_TRAIN_LBL / f"{img_path.stem}.txt"
    # Copy original
    dst_img = EXP_TRAIN_IMG / img_path.name
    dst_lbl = EXP_TRAIN_LBL / f"{img_path.stem}.txt"
    shutil.copy2(img_path, dst_img)
    if lbl_path.exists():
        shutil.copy2(lbl_path, dst_lbl)
    else:
        dst_lbl.touch()
    total_train_imgs += 1
    
    # Check if image contains Fibre (cid=0) or Film (cid=2)
    has_fibre = False
    has_film = False
    if lbl_path.exists():
        with open(lbl_path) as fp:
            for line in fp:
                line = line.strip()
                if line:
                    cid = int(line.split()[0])
                    if cid == 0: has_fibre = True
                    if cid == 2: has_film = True
                    
    # Minority Oversampling:
    # If image contains Fibre, create 5 augmented copies (rotations + flips)
    # If image contains Film, create 2 augmented copies
    copies = 0
    if has_fibre:
        copies = 5
    elif has_film:
        copies = 2
        
    if copies > 0:
        img = cv2.imread(str(img_path))
        with open(lbl_path) as fp:
            lbl_lines = fp.readlines()
            
        for c_idx in range(copies):
            aug_name = f"{img_path.stem}_aug{c_idx+1}"
            aug_img_path = EXP_TRAIN_IMG / f"{aug_name}.png"
            aug_lbl_path = EXP_TRAIN_LBL / f"{aug_name}.txt"
            
            if c_idx == 0:
                # Horizontal Flip
                aug_img = cv2.flip(img, 1)
                new_lines = []
                for l in lbl_lines:
                    parts = l.strip().split()
                    cid, cx, cy, w, h = int(parts[0]), float(parts[1]), float(parts[2]), float(parts[3]), float(parts[4])
                    new_cx = 1.0 - cx
                    new_lines.append(f"{cid} {new_cx:.6f} {cy:.6f} {w:.6f} {h:.6f}\n")
            elif c_idx == 1:
                # Vertical Flip
                aug_img = cv2.flip(img, 0)
                new_lines = []
                for l in lbl_lines:
                    parts = l.strip().split()
                    cid, cx, cy, w, h = int(parts[0]), float(parts[1]), float(parts[2]), float(parts[3]), float(parts[4])
                    new_cy = 1.0 - cy
                    new_lines.append(f"{cid} {cx:.6f} {new_cy:.6f} {w:.6f} {h:.6f}\n")
            elif c_idx == 2:
                # 90 deg rotation clockwise
                aug_img = cv2.rotate(img, cv2.ROTATE_90_CLOCKWISE)
                new_lines = []
                for l in lbl_lines:
                    parts = l.strip().split()
                    cid, cx, cy, w, h = int(parts[0]), float(parts[1]), float(parts[2]), float(parts[3]), float(parts[4])
                    new_cx = 1.0 - cy
                    new_cy = cx
                    new_lines.append(f"{cid} {new_cx:.6f} {new_cy:.6f} {h:.6f} {w:.6f}\n")
            elif c_idx == 3:
                # 180 deg rotation
                aug_img = cv2.rotate(img, cv2.ROTATE_180)
                new_lines = []
                for l in lbl_lines:
                    parts = l.strip().split()
                    cid, cx, cy, w, h = int(parts[0]), float(parts[1]), float(parts[2]), float(parts[3]), float(parts[4])
                    new_lines.append(f"{cid} {1.0-cx:.6f} {1.0-cy:.6f} {w:.6f} {h:.6f}\n")
            else:
                # 270 deg rotation
                aug_img = cv2.rotate(img, cv2.ROTATE_90_COUNTERCLOCKWISE)
                new_lines = []
                for l in lbl_lines:
                    parts = l.strip().split()
                    cid, cx, cy, w, h = int(parts[0]), float(parts[1]), float(parts[2]), float(parts[3]), float(parts[4])
                    new_cx = cy
                    new_cy = 1.0 - cx
                    new_lines.append(f"{cid} {new_cx:.6f} {new_cy:.6f} {h:.6f} {w:.6f}\n")
                    
            cv2.imwrite(str(aug_img_path), aug_img)
            with open(aug_lbl_path, "w") as fp:
                fp.writelines(new_lines)
            total_train_imgs += 1

print(f"Total training images after minority oversampling: {total_train_imgs}")

# Count new class representation in training set
lbls = list(EXP_TRAIN_LBL.glob("*.txt"))
from collections import Counter
new_counts = Counter()
for l in lbls:
    with open(l) as fp:
        for line in fp:
            line = line.strip()
            if line:
                new_counts[int(line.split()[0])] += 1
names = {0: 'Fibre', 1: 'Fragment', 2: 'Film', 3: 'Pellet'}
print("New training annotation distribution:")
for c in range(4):
    print(f"  {names[c]}: {new_counts[c]} annotations")

# 3. Create dataset YAML
yaml_path = EXP_DATA_DIR / "dataset.yaml"
yaml_content = f"""path: {EXP_DATA_DIR.as_posix()}
train: train/images
val: val/images

names:
  0: Fibre
  1: Fragment
  2: Film
  3: Pellet
"""
with open(yaml_path, "w") as f:
    f.write(yaml_content)
print(f"Created YAML: {yaml_path}")

# 4. Train Experimental Model with cls=1.5 and cosine LR
print("\n[*] Starting Experimental YOLO Training (CPU, 10 epochs, cls=1.5)...")
model = YOLO("yolo11n.pt")
results = model.train(
    data=str(yaml_path),
    epochs=10,
    imgsz=416,
    batch=8,
    cls=1.5,
    cos_lr=True,
    device="cpu",
    workers=0,
    seed=42,
    project=str(BASE_DIR / "models" / "runs" / "detect"),
    name="exp_balanced_yolo",
    exist_ok=True,
    verbose=True
)

# Copy best weights to models/microcount_yolo_exp_balanced.pt
best_weights = BASE_DIR / "models" / "runs" / "detect" / "exp_balanced_yolo" / "weights" / "best.pt"
target_exp_pt = BASE_DIR / "models" / "microcount_yolo_exp_balanced.pt"
if best_weights.exists():
    shutil.copy2(best_weights, target_exp_pt)
    import hashlib
    sha = hashlib.sha256(open(target_exp_pt, "rb").read()).hexdigest()
    print(f"\n[+] SUCCESS: Saved experimental model to: {target_exp_pt}")
    print(f"    SHA-256: {sha}")
else:
    print(f"[!] Warning: {best_weights} not found.")
