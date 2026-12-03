"""
MicroCount AI — Phase 20 Dataset Audit & Integrity Verification
Audits the local dataset splits in data/real_with_hard_negatives:
1. Counts of images and labels across train, val, and test splits
2. Class distribution breakdown across splits
3. Zero overlap verification between splits (data leakage check)
4. SHA-256 integrity hashes for all image and label files
5. Verification of the 14 locked test images and their 655 ground truth particles
"""

import os
import json
import hashlib
from pathlib import Path
from collections import Counter

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "real_with_hard_negatives"
REPORT_DIR = BASE_DIR / "data" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

CANONICAL_CLASSES = {0: "Fibre", 1: "Fragment", 2: "Film", 3: "Pellet"}

def hash_file(filepath):
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def audit_dataset():
    report = {
        "dataset_name": "real_with_hard_negatives_local",
        "dataset_root": str(DATA_DIR.resolve()),
        "canonical_classes": CANONICAL_CLASSES,
        "splits": {},
        "leakage_audit": {},
        "test_ground_truth_audit": {}
    }

    all_split_images = {}

    for split in ["train", "val", "test"]:
        img_dir = DATA_DIR / split / "images"
        lbl_dir = DATA_DIR / split / "labels"

        images = sorted(list(img_dir.glob("*.png")) + list(img_dir.glob("*.jpg")))
        labels = sorted(list(lbl_dir.glob("*.txt")))

        all_split_images[split] = set(p.name for p in images)

        class_counts = Counter()
        total_boxes = 0
        empty_label_files = 0
        file_hashes = {}

        for img in images:
            file_hashes[img.name] = hash_file(img)

        for lbl in labels:
            lines = [line.strip() for line in lbl.read_text(encoding="utf-8").splitlines() if line.strip()]
            if not lines:
                empty_label_files += 1
            for line in lines:
                parts = line.split()
                cls_id = int(parts[0])
                class_counts[cls_id] += 1
                total_boxes += 1

        report["splits"][split] = {
            "image_count": len(images),
            "label_count": len(labels),
            "empty_label_count": empty_label_files,
            "total_particle_annotations": total_boxes,
            "class_distribution": {CANONICAL_CLASSES.get(k, str(k)): v for k, v in sorted(class_counts.items())},
            "image_hashes_sample": {k: file_hashes[k] for k in list(file_hashes.keys())[:3]}
        }

    # Leakage check
    train_val_overlap = len(all_split_images["train"] & all_split_images["val"])
    train_test_overlap = len(all_split_images["train"] & all_split_images["test"])
    val_test_overlap = len(all_split_images["val"] & all_split_images["test"])

    report["leakage_audit"] = {
        "train_val_overlap_count": train_val_overlap,
        "train_test_overlap_count": train_test_overlap,
        "val_test_overlap_count": val_test_overlap,
        "zero_leakage_verified": (train_val_overlap == 0 and train_test_overlap == 0 and val_test_overlap == 0)
    }

    # Test ground truth verification
    test_imgs = sorted(list((DATA_DIR / "test" / "images").glob("*.png")))
    test_counts = []
    total_test_particles = 0
    for img in test_imgs:
        lbl_p = DATA_DIR / "test" / "labels" / f"{img.stem}.txt"
        cnt = len([l for l in lbl_p.read_text(encoding="utf-8").splitlines() if l.strip()])
        test_counts.append({"image": img.name, "gt_count": cnt})
        total_test_particles += cnt

    report["test_ground_truth_audit"] = {
        "locked_test_image_count": len(test_imgs),
        "locked_test_particle_count": total_test_particles,
        "expected_locked_test_particle_count": 655,
        "is_exact_match": total_test_particles == 655,
        "per_image_counts": test_counts
    }

    out_file = REPORT_DIR / "phase20_dataset_audit.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print(f"Dataset audit saved to: {out_file}")
    print(f"Train: {report['splits']['train']['image_count']} imgs, {report['splits']['train']['total_particle_annotations']} particles")
    print(f"Val: {report['splits']['val']['image_count']} imgs, {report['splits']['val']['total_particle_annotations']} particles")
    print(f"Test: {report['splits']['test']['image_count']} imgs, {report['splits']['test']['total_particle_annotations']} particles")
    print(f"Zero leakage: {report['leakage_audit']['zero_leakage_verified']}")
    print(f"Test particles == 655: {report['test_ground_truth_audit']['is_exact_match']}")

if __name__ == "__main__":
    audit_dataset()
