import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# In test_splinter2.png:
# It starts at (1115, 475) and goes to (1240, 580).
# But the visible needle extends further down-right to (1275, 595)!
# Let's cover the full length:
poly_splinter = [
    [1115, 470], [1275, 588], [1268, 598], [1108, 480]
]

vis = img.copy()
cv2.polylines(vis, [np.array(poly_splinter)], True, (0, 165, 255), 2)
cv2.imwrite('data/real_user_uploads/test_splinter_perfect.png', vis)
print("Saved test_splinter_perfect.png")
