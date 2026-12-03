import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# In test_splinter_dead_center.png:
# The orange box is directly parallel to the glass splinter, but offset to the right by ~18px!
# The splinter itself is at:
# Top apex: x ≈ 1125, y ≈ 485
# Bottom-right end: x ≈ 1248, y ≈ 580
# Let's shift the polygon by dx = -23, dy = -23:
# poly_splinter was: [[1148, 508], [1276, 598], [1266, 612], [1138, 522]]
# With dx = -23, dy = -23:
poly_splinter = [
    [1125, 485], [1253, 575], [1243, 589], [1115, 499]
]

vis = img.copy()
cv2.polylines(vis, [np.array(poly_splinter)], True, (0, 165, 255), 2)
cv2.imwrite('data/real_user_uploads/test_splinter_bullseye.png', vis)
print("Saved test_splinter_bullseye.png")
