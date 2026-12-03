"""
MicroCount AI — Phase 14: Hard-Negative Dataset Preparation
Constructs an expanded training and validation split that incorporates all 27 clean blank membrane controls
as true hard negatives (empty label files), teaching the detection network to actively suppress
cellulose pore activations, optical rings, and background textures.

Splits:
- Train: 56 original real images + 20 blank membrane controls = 76 training images
- Val: 14 original real images + 7 blank membrane controls = 21 validation images
- Test: 14 original real images (LOCKED test set remains 100% identical and isolated)
"""

import os
import shutil
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
REAL_SPLIT = BASE_DIR / "data" / "real" / "split"
BG_DIR = BASE_DIR / "data" / "background"
DEST_SPLIT = BASE_DIR / "data" / "real_with_hard_negatives"
YAML_PATH = BASE_DIR / "data" / "hard_negatives_microplastics.yaml"

def prepare_dataset():
    print("="*80)
    print("TASK 4: PREPARING HARD-NEGATIVE TRAINING & VALIDATION DATASET")
    print("="*80)

    # Clean destination if needed
    for split in ["train", "val", "test"]:
        (DEST_SPLIT / split / "images").mkdir(parents=True, exist_ok=True)
        (DEST_SPLIT / split / "labels").mkdir(parents=True, exist_ok=True)

    # 1. Copy base split images and labels
    for split in ["train", "val", "test"]:
        src_img_dir = REAL_SPLIT / split / "images"
        src_lbl_dir = REAL_SPLIT / split / "labels"
        dst_img_dir = DEST_SPLIT / split / "images"
        dst_lbl_dir = DEST_SPLIT / split / "labels"

        for img_p in src_img_dir.glob("*.*"):
            shutil.copy2(img_p, dst_img_dir / img_p.name)
            lbl_p = src_lbl_dir / f"{img_p.stem}.txt"
            if lbl_p.exists():
                shutil.copy2(lbl_p, dst_lbl_dir / lbl_p.name)
            else:
                (dst_lbl_dir / f"{img_p.stem}.txt").write_text("")

    # 2. Distribute 27 blank membrane controls
    # 20 to train, 7 to val (locked test set is never contaminated!)
    blank_imgs = sorted(list(BG_DIR.glob("*.png")) + list(BG_DIR.glob("*.jpg")))
    print(f"Total blank membrane controls found: {len(blank_imgs)}")

    train_blanks = blank_imgs[:20]
    val_blanks = blank_imgs[20:27]

    for b_p in train_blanks:
        target_img = DEST_SPLIT / "train" / "images" / f"HN_{b_p.name}"
        target_lbl = DEST_SPLIT / "train" / "labels" / f"HN_{b_p.stem}.txt"
        shutil.copy2(b_p, target_img)
        target_lbl.write_text("")  # 0 annotations = hard negative background

    for b_p in val_blanks:
        target_img = DEST_SPLIT / "val" / "images" / f"HN_{b_p.name}"
        target_lbl = DEST_SPLIT / "val" / "labels" / f"HN_{b_p.stem}.txt"
        shutil.copy2(b_p, target_img)
        target_lbl.write_text("")  # 0 annotations = hard negative background

    train_count = len(list((DEST_SPLIT / "train" / "images").glob("*.*")))
    val_count = len(list((DEST_SPLIT / "val" / "images").glob("*.*")))
    test_count = len(list((DEST_SPLIT / "test" / "images").glob("*.*")))

    print(f"Destination splits prepared:")
    print(f"  Train: {train_count} images (including 20 hard-negative blank membranes)")
    print(f"  Val:   {val_count} images (including 7 hard-negative blank membranes)")
    print(f"  Test:  {test_count} images (LOCKED, unpolluted ground truth)")

    # 3. Create dataset YAML
    yaml_content = f"""# MicroCount AI - Hard-Negative Microscopy Dataset
path: {str(DEST_SPLIT).replace('\\', '/')}
train: train/images
val: val/images
test: test/images

nc: 4
names: ['Fibre', 'Fragment', 'Film', 'Pellet']
"""
    YAML_PATH.write_text(yaml_content, encoding="utf-8")
    print(f"Dataset YAML generated at: {YAML_PATH}")

if __name__ == "__main__":
    prepare_dataset()
