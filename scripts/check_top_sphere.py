import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# 1. Glass Needle 2 (parallel splinter):
# In splinter_crop.png (starts at y=500, x=1140):
# Slanted filament from top-left of crop to bottom-right:
# top end: x ≈ 1142, y ≈ 515
# bottom-right end: x ≈ 1265, y ≈ 626
# Width ~12 px

# 2. Large Bottom-Right Shard:
# In lr_shard_crop.png (starts at y=880, x=1220):
# Apex / top: x ≈ 1320, y ≈ 890
# Left tip: x ≈ 1230, y ≈ 1015
# Bottom right: x ≈ 1315, y ≈ 1060
# Right edge: x ≈ 1335, y ≈ 980

# 3. Real Red Pellet: cx=555, cy=804, r=21
# 4. Mid-Left Clear Pellet 1: cx=119, cy=554, r=47
# 5. Far-Left Edge Clear Pellet 2: cx=11, cy=616, r=41 (clip to visible canvas!)

# Let's verify top clear sphere center:
# In our previous Hough test:
# Verified Top Clear Sphere: cx=748, cy=91, r=54 -> WAIT, let's verify top region!
roi_top = img[70:220, 710:860]
c_top = img[70:220, 710:860].copy()
cv2.circle(c_top, (788 - 710, 146 - 70), 54, (0, 255, 0), 2)
cv2.imwrite('data/real_user_uploads/verify_top_sphere.png', c_top)
print("Saved verify_top_sphere.png")
