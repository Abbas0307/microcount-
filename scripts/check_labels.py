import os
import glob

CLASS_NAMES = ['Fibre', 'Fragment', 'Film', 'Pellet']

def inspect_labels(label_dir):
    print(f"\n--- Checking annotations in {label_dir} ---")
    files = glob.glob(os.path.join(label_dir, "*.txt"))
    class_counts = {c: 0 for c in CLASS_NAMES}
    files_with_classes = {c: [] for c in CLASS_NAMES}
    for f in files:
        lines = open(f).read().strip().split('\n')
        for l in lines:
            if not l.strip(): continue
            parts = l.strip().split()
            cls_id = int(parts[0])
            if cls_id < len(CLASS_NAMES):
                cls_name = CLASS_NAMES[cls_id]
                class_counts[cls_name] += 1
                base = os.path.splitext(os.path.basename(f))[0]
                if base not in files_with_classes[cls_name]:
                    files_with_classes[cls_name].append(base)
    print("Class counts:", class_counts)
    for c in CLASS_NAMES:
        print(f"  {c} ({len(files_with_classes[c])} files): {files_with_classes[c][:3]}")

inspect_labels("data/real/split/val/labels")
inspect_labels("data/real_with_hard_negatives/val/labels")
inspect_labels("data/validation/labels")
