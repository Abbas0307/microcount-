from pathlib import Path
from collections import Counter

v_lbls = sorted(list(Path('data/real_with_hard_negatives/val/labels').glob('*.txt')))
counts = Counter()
names = {0: 'Fibre', 1: 'Fragment', 2: 'Film', 3: 'Pellet'}

for l in v_lbls:
    for line in open(l).read().splitlines():
        if line.strip():
            cls_id = int(line.split()[0])
            counts[cls_id] += 1

print("=== VALIDATION GROUND TRUTH CLASSES ===")
for cid in range(4):
    print(f"Class {cid} ({names[cid]}): {counts[cid]}")
print(f"Total GT: {sum(counts.values())}")
