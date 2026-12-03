import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# In test_splinter_perfect4.png:
# It's at [1140, 475]...
# Shift dx = +18, dy = +18:
poly_splinter = [
    [1158, 493], [1266, 598], [1252, 612], [1144, 507]
]

vis = img.copy()
cv2.polylines(vis, [np.array(poly_splinter)], True, (0, 165, 255), 2)
cv2.imwrite('data/real_user_uploads/test_splinter_lock.png', vis)
print("Saved test_splinter_lock.png")
