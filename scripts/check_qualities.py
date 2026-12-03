import os
import glob
import cv2

def test_image_quality(p):
    img = cv2.imread(p)
    if img is None:
        return "Failed to read"
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    var = cv2.Laplacian(gray, cv2.CV_64F).var()
    mean_lum = gray.mean()
    return f"size={img.shape[1]}x{img.shape[0]}, focus={var:.1f}, lum={mean_lum:.1f}"

dirs = [
    'data/raw',
    'data/real/split/val/images',
    'data/real/split/test/images',
    'data/validation/images',
    'data/background'
]

for d in dirs:
    print(f"\n--- {d} ---")
    files = [f for f in os.listdir(d) if f.lower().endswith(('.png', '.jpg'))]
    for f in files[:4]:
        p = os.path.join(d, f)
        print(f"  {f}: {test_image_quality(p)}")
