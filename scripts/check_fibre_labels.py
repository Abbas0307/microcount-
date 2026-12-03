import os
import glob
inspect_labels = lambda d: [print(f, open(f).read().strip()) for f in glob.glob(d + "/*.txt") if any(l.startswith('0 ') for l in open(f).read().splitlines())]
print("Files with class 0 (Fibre) in train:")
inspect_labels("data/real/split/train/labels")
