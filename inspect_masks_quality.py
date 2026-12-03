import cv2
import numpy as np

img = cv2.imread('C:/Users/HP/Downloads/WhatsApp Image 2026-11-14 at 1.15.14 PM.jpeg')
h, w = img.shape[:2]
print(f"Image shape: {w}x{h}")

# 1. Let's inspect the CILATE with white hairs:
# Where is the full ciliate organism, including the body AND the full radiating ciliary fringe?
# Let's crop X: 750..1100, Y: 450..750
cilia_crop = img[450:750, 750:1100]
cv2.imwrite('cilia_full_crop.png', cilia_crop)

# 2. Let's inspect the BLUE FIBRE:
# Why does it have a fat blob on the left?
# Where is the actual blue filament?
b = img[:, :, 0].astype(int)
g = img[:, :, 1].astype(int)
r = img[:, :, 2].astype(int)
blue_diff = b - np.maximum(g, r)
cv2.imwrite('blue_diff.png', np.clip(blue_diff * 4, 0, 255).astype(np.uint8))

# 3. Let's inspect the CENTRIC DIATOM (lower-left circular disc):
disc_crop = img[580:750, 160:320]
cv2.imwrite('disc_crop.png', disc_crop)

print("Saved inspection crops!")
