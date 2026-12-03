import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# In verify_red.png:
# The crop starts at y=750, x=520.
# The red bead is at x_crop ≈ 38, y_crop ≈ 52.
# So in full image: cx = 520 + 38 = 558, cy = 750 + 52 = 802!
# Radius r ≈ 22!
roi_red = img[750:850, 520:600].copy()
cv2.circle(roi_red, (558 - 520, 802 - 750), 22, (0, 0, 255), 2)
cv2.imwrite('data/real_user_uploads/verify_red_perfect.png', roi_red)

# Let's also check verify_fl2 (the far left edge sphere):
roi_fl2 = img[560:670, 0:90].copy()
# Looking at left_region_grid.png:
# The sphere is at x ≈ 25, y ≈ 620, radius ≈ 42
cv2.circle(roi_fl2, (25, 620 - 560), 42, (0, 255, 0), 2)
cv2.imwrite('data/real_user_uploads/verify_fl2_perfect.png', roi_fl2)
