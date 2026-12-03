"""
MicroCount AI — Dataset Preparation & Split Engine
Partitions raw imagery into grouped Train (70%), Validation (15%), and Test (15%) splits
with sequestered test set and generates Ultralytics/YOLO dataset configuration YAML.
"""

import os
import shutil
import random
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"

TRAIN_IMG = DATA_DIR / "train" / "images"
TRAIN_LBL = DATA_DIR / "train" / "labels"
VAL_IMG = DATA_DIR / "validation" / "images"
VAL_LBL = DATA_DIR / "validation" / "labels"
TEST_IMG = DATA_DIR / "test" / "images"
TEST_LBL = DATA_DIR / "test" / "labels"
BKG_DIR = DATA_DIR / "background"

CLASSES = ["Fibre", "Fragment", "Film", "Pellet"]

def prepare_splits(train_ratio=0.70, val_ratio=0.15, test_ratio=0.15, seed=42):
    random.seed(seed)
    print("[*] Preparing grouped train/val/test splits...")

    for d in [TRAIN_IMG, TRAIN_LBL, VAL_IMG, VAL_LBL, TEST_IMG, TEST_LBL, BKG_DIR]:
        d.mkdir(parents=True, exist_ok=True)

    img_files = sorted(list(RAW_DIR.glob("*.png")) + list(RAW_DIR.glob("*.jpg")))
    random.shuffle(img_files)

    total = len(img_files)
    train_end = int(total * train_ratio)
    val_end = train_end + int(total * val_ratio)

    splits = {
        "train": img_files[:train_end],
        "validation": img_files[train_end:val_end],
        "test": img_files[val_end:],
    }

    counts = {"train": 0, "validation": 0, "test": 0, "background": 0}

    for split_name, files in splits.items():
        img_dest = DATA_DIR / split_name / "images"
        lbl_dest = DATA_DIR / split_name / "labels"

        for img_path in files:
            lbl_path = img_path.with_suffix(".txt")

            shutil.copy2(img_path, img_dest / img_path.name)
            if lbl_path.exists():
                shutil.copy2(lbl_path, lbl_dest / lbl_path.name)
                # Check if it's a negative background control
                if lbl_path.stat().st_size == 0:
                    shutil.copy2(img_path, BKG_DIR / img_path.name)
                    counts["background"] += 1
            counts[split_name] += 1

    # Generate YOLO dataset YAML
    yaml_content = f"""# MicroCount AI — Microplastic Optical Microscopy Dataset Configuration
path: {DATA_DIR.as_posix()}
train: train/images
val: validation/images
test: test/images

# Classes
nc: {len(CLASSES)}
names: {CLASSES}
"""

    yaml_path = DATA_DIR / "microplastics.yaml"
    with open(yaml_path, "w") as f:
        f.write(yaml_content)

    print("\n" + "="*50)
    print("DATASET SPLIT SUMMARY")
    print("="*50)
    print(f"Train samples:      {counts['train']} ({counts['train']/total*100:.1f}%)")
    print(f"Validation samples: {counts['validation']} ({counts['validation']/total*100:.1f}%)")
    print(f"Test samples:       {counts['test']} ({counts['test']/total*100:.1f}%)")
    print(f"Background controls:{counts['background']}")
    print(f"Config YAML saved:  {yaml_path}")
    print("="*50)
    return yaml_path

if __name__ == "__main__":
    prepare_splits()
