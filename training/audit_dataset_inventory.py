import os
from pathlib import Path
from collections import Counter

CLASSES = ["Fibre", "Fragment", "Film", "Pellet"]

def count_labels(label_dir):
    p = Path(label_dir)
    if not p.exists():
        return 0, Counter()
    total = 0
    counts = Counter()
    for lp in p.glob("*.txt"):
        content = lp.read_text(encoding="utf-8").strip()
        if content:
            for line in content.splitlines():
                parts = line.split()
                if len(parts) >= 5:
                    c = int(parts[0])
                    counts[c] += 1
                    total += 1
    return total, counts

print("=" * 80)
print("DATASET INVENTORY ACROSS ALL DATA DIRECTORIES")
print("=" * 80)

dirs_to_check = [
    ("Real Train Split (data/real_with_hard_negatives/train)", "data/real_with_hard_negatives/train/labels"),
    ("Real Val Split (data/real_with_hard_negatives/val)", "data/real_with_hard_negatives/val/labels"),
    ("Real Test Split (data/real_with_hard_negatives/test)", "data/real_with_hard_negatives/test/labels"),
    ("Original Real All (data/real/labels)", "data/real/labels"),
    ("YOLO Annotations (data/annotations/yolo)", "data/annotations/yolo"),
]

grand_train_val_test = Counter()
for name, pth in dirs_to_check[:3]:
    tot, c = count_labels(pth)
    grand_train_val_test += c
    c_named = {CLASSES[k]: v for k, v in sorted(c.items())}
    print(f"\n{name}:")
    print(f"  Total annotations: {tot}")
    print(f"  Class breakdown: {c_named}")

c_all_named = {CLASSES[k]: v for k, v in sorted(grand_train_val_test.items())}
print("\n" + "-" * 80)
print(f"COMBINED AUTHORITATIVE CORPUS (Train + Val + Test = 119 images):")
print(f"  Total annotations: {sum(grand_train_val_test.values())}")
print(f"  Class breakdown: {c_all_named}")
print("-" * 80)

for name, pth in dirs_to_check[3:]:
    tot, c = count_labels(pth)
    c_named = {CLASSES[k]: v for k, v in sorted(c.items())}
    print(f"\n{name}:")
    print(f"  Total annotations: {tot}")
    print(f"  Class breakdown: {c_named}")
