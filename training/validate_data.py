"""
MicroCount AI — Dataset Validation & Integrity Checker
Verifies bounding box normalized coordinates, checks for missing annotations,
detects duplicate or corrupted images, validates class boundaries, and checks negative controls.
"""

import os
import cv2
import hashlib
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"

CLASSES = ["Fibre", "Fragment", "Film", "Pellet"]

def validate_dataset(directory=RAW_DIR):
    print(f"[*] Validating microplastic dataset in: {directory}")
    img_files = list(directory.glob("*.png")) + list(directory.glob("*.jpg"))
    
    if not img_files:
        print("[!] No image files found to validate.")
        return False

    report = {
        "total_images": len(img_files),
        "valid_images": 0,
        "corrupted_images": 0,
        "missing_annotations": 0,
        "empty_label_files": 0,
        "invalid_bboxes": 0,
        "invalid_class_ids": 0,
        "duplicate_images": 0,
        "class_counts": {c: 0 for c in CLASSES},
        "errors": []
    }

    seen_hashes = {}

    for img_path in img_files:
        lbl_path = img_path.with_suffix(".txt")

        # 1. Image decodability & corruption check
        img = cv2.imread(str(img_path))
        if img is None:
            report["corrupted_images"] += 1
            report["errors"].append(f"Corrupted image file: {img_path.name}")
            continue

        h, w, c = img.shape
        if h < 200 or w < 200:
            report["errors"].append(f"Resolution too low ({w}x{h}): {img_path.name}")

        # 2. Duplicate image detection via MD5 hash
        with open(img_path, "rb") as f:
            file_hash = hashlib.md5(f.read()).hexdigest()
        if file_hash in seen_hashes:
            report["duplicate_images"] += 1
            report["errors"].append(f"Duplicate image found: {img_path.name} matches {seen_hashes[file_hash]}")
        else:
            seen_hashes[file_hash] = img_path.name

        # 3. Label file check
        if not lbl_path.exists():
            report["missing_annotations"] += 1
            report["errors"].append(f"Missing annotation file for {img_path.name}")
            continue

        # 4. Annotation parsing
        with open(lbl_path, "r") as f:
            lines = [line.strip() for line in f.readlines() if line.strip()]

        if len(lines) == 0:
            report["empty_label_files"] += 1
            # Valid negative control

        for idx, line in enumerate(lines):
            parts = line.split()
            if len(parts) != 5:
                report["invalid_bboxes"] += 1
                report["errors"].append(f"Malformed label line in {lbl_path.name} line {idx+1}: '{line}'")
                continue

            try:
                cls_id = int(parts[0])
                xc = float(parts[1])
                yc = float(parts[2])
                bw = float(parts[3])
                bh = float(parts[4])
            except ValueError:
                report["invalid_bboxes"] += 1
                report["errors"].append(f"Non-numeric values in {lbl_path.name}: '{line}'")
                continue

            # Class ID boundary check
            if cls_id < 0 or cls_id >= len(CLASSES):
                report["invalid_class_ids"] += 1
                report["errors"].append(f"Invalid class ID {cls_id} in {lbl_path.name}")
                continue

            # Normalized coordinate boundaries check: [0, 1]
            if not (0.0 <= xc <= 1.0 and 0.0 <= yc <= 1.0 and 0.0 < bw <= 1.0 and 0.0 < bh <= 1.0):
                report["invalid_bboxes"] += 1
                report["errors"].append(f"Normalized coord out of bounds in {lbl_path.name}: {line}")
                continue

            report["class_counts"][CLASSES[cls_id]] += 1

        report["valid_images"] += 1

    print("\n" + "="*50)
    print("DATASET VALIDATION SUMMARY")
    print("="*50)
    print(f"Total Images Checked:     {report['total_images']}")
    print(f"Valid Images:             {report['valid_images']}")
    print(f"Corrupted Images:         {report['corrupted_images']}")
    print(f"Duplicate Images:         {report['duplicate_images']}")
    print(f"Missing Annotations:      {report['missing_annotations']}")
    print(f"Negative Control Images:  {report['empty_label_files']}")
    print(f"Invalid Bounding Boxes:   {report['invalid_bboxes']}")
    print(f"Invalid Class IDs:        {report['invalid_class_ids']}")
    print(f"Verified Class Instances: {report['class_counts']}")
    print("="*50)

    is_clean = (
        report["corrupted_images"] == 0 and
        report["missing_annotations"] == 0 and
        report["invalid_bboxes"] == 0 and
        report["invalid_class_ids"] == 0
    )

    if is_clean:
        print("[PASS] DATASET INTEGRITY CHECK PASSED: 100% Valid.")
    else:
        print(f"[!] Validation Warnings/Errors: {len(report['errors'])}")
        for err in report["errors"][:10]:
            print(f"   - {err}")

    return is_clean

if __name__ == "__main__":
    validate_dataset()
