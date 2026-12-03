import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# In test_splinter_perfect.png:
# The splinter starts slightly higher and to the right:
# Apex: x ≈ 1150, y ≈ 485
# Bottom-right: x ≈ 1285, y ≈ 596
# Width ~14px
poly_splinter = [
    [1148, 482], [1282, 590], [1272, 602], [1138, 494]
]

vis = img.copy()
cv2.polylines(vis, [np.array(poly_splinter)], True, (0, 165, 255), 2)
cv2.imwrite('data/real_user_uploads/test_splinter_aligned.png', vis)
print("Saved test_splinter_aligned.png")
