import os
import glob
from PIL import Image

def summarize_dir(dirpath, max_files=5):
    files = [f for f in os.listdir(dirpath) if f.lower().endswith(('.jpg', '.png', '.jpeg'))]
    print(f"\nDirectory: {dirpath} ({len(files)} images)")
    for f in files[:max_files]:
        p = os.path.join(dirpath, f)
        im = Image.open(p)
        print(f"  {f}: format={im.format}, size={im.size}, mode={im.mode}")

summarize_dir('data/external/sombsuk_2025/nylon_images/Nylon')
summarize_dir('data/external/sombsuk_2025/pe_images/PE')
summarize_dir('data/background')
summarize_dir('data/real/split/val/images')
summarize_dir('data/real_with_hard_negatives/real_background_patches')
