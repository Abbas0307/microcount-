"""
MicroCount AI — Grouped Dataset Splitter for Real Microscopy Data
Splits real images by experimental group (zero data leakage) into train, val, and test.
Generates data/real_microplastics.yaml for YOLO training.
"""

import shutil
from pathlib import Path
from collections import defaultdict, Counter

BASE_DIR = Path(__file__).resolve().parent.parent
REAL_DIR = BASE_DIR / "data" / "real"
IMAGES_DIR = REAL_DIR / "images"
LABELS_DIR = REAL_DIR / "labels"
SPLIT_DIR = REAL_DIR / "split"

def split_real_dataset():
    print("=" * 70)
    print(" MICROCOUNT AI: REAL DATASET GROUPED SPLITTER (ZERO DATA LEAKAGE)")
    print("=" * 70)
    
    if SPLIT_DIR.exists():
        shutil.rmtree(SPLIT_DIR)
        
    for subset in ["train", "val", "test"]:
        (SPLIT_DIR / subset / "images").mkdir(parents=True, exist_ok=True)
        (SPLIT_DIR / subset / "labels").mkdir(parents=True, exist_ok=True)
        
    # Group images
    groups = defaultdict(list)
    for img_path in sorted(list(IMAGES_DIR.glob("*.png"))):
        parts = img_path.name.split("_")
        grp = f"{parts[1]}_{parts[2]}_{parts[3]}"
        groups[grp].append(img_path)
        
    print(f"Identified {len(groups)} distinct physical experimental groups:")
    for g, img_list in sorted(groups.items()):
        print(f" - Group {g}: {len(img_list)} images")
        
    # Define strictly isolated partitions:
    # Train: 4 groups (56 images, 66.7%)
    # Val:   1 group  (14 images, 16.7%)
    # Test:  1 group  (14 images, 16.7%)
    train_groups = ["PE_SDS_0.01mM", "PE_SDS_0.025", "PS_SDS_0.01mM", "PS_SDS_0.025"]
    val_groups = ["PE_SDS_0.1"]
    test_groups = ["PS_SDS_0.1"]
    
    subset_mapping = {}
    for g in train_groups: subset_mapping[g] = "train"
    for g in val_groups: subset_mapping[g] = "val"
    for g in test_groups: subset_mapping[g] = "test"
    
    counts = {"train": {"images": 0, "annotations": 0, "classes": Counter()},
              "val": {"images": 0, "annotations": 0, "classes": Counter()},
              "test": {"images": 0, "annotations": 0, "classes": Counter()}}
              
    for grp, img_list in groups.items():
        subset = subset_mapping[grp]
        for img_path in img_list:
            lbl_path = LABELS_DIR / f"{img_path.stem}.txt"
            dst_img = SPLIT_DIR / subset / "images" / img_path.name
            dst_lbl = SPLIT_DIR / subset / "labels" / f"{img_path.stem}.txt"
            
            shutil.copy2(img_path, dst_img)
            if lbl_path.exists():
                shutil.copy2(lbl_path, dst_lbl)
                with open(lbl_path, "r", encoding="utf-8") as f:
                    for line in f:
                        parts = line.strip().split()
                        if parts:
                            cls_id = int(parts[0])
                            counts[subset]["classes"][cls_id] += 1
                            counts[subset]["annotations"] += 1
            else:
                dst_lbl.touch()
                
            counts[subset]["images"] += 1
            
    print("\nDataset Split Summary (Zero Leakage Across Acquisition Sessions):")
    for s in ["train", "val", "test"]:
        print(f"[{s.upper()}] Images: {counts[s]['images']} | Total Particle Annotations: {counts[s]['annotations']}")
        print(f"       Class distribution: {dict(counts[s]['classes'])}")
        
    # Write YOLO YAML
    yaml_path = BASE_DIR / "data" / "real_microplastics.yaml"
    yaml_content = f"""# MicroCount AI - Real Microscopy Dataset Configuration
path: {SPLIT_DIR.as_posix()}
train: train/images
val: val/images
test: test/images

nc: 4
names: ['Fibre', 'Fragment', 'Film', 'Pellet']
"""
    with open(yaml_path, "w", encoding="utf-8") as yf:
        yf.write(yaml_content)
        
    print(f"\nYOLO configuration written to: {yaml_path}")
    print("=" * 70)

if __name__ == "__main__":
    split_real_dataset()
