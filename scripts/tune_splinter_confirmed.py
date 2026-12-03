import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# In test_splinter_perfect_hit.png:
# Shift down-right by dx = +10, dy = +10:
poly_splinter = [
    [1182, 517], [1290, 622], [1276, 636], [1168, 531]
]

vis = img.copy()
cv2.polylines(vis, [np.array(poly_splinter)], True, (0, 165, 255), 2)
cv2.imwrite('data/real_user_uploads/test_splinter_bullseye_confirmed.png', vis)
print("Saved test_splinter_bullseye_confirmed.png")
