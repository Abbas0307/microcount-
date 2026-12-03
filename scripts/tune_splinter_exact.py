import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# In test_splinter_perfect3.png:
# It starts at (1139, 480).
# The actual needle tip is at x ≈ 1152, y ≈ 485.
# And it extends down to x ≈ 1285, y ≈ 600.
# So shift dx = +15, dy = +12:
poly_splinter = [
    [1154, 492], [1282, 582], [1272, 596], [1144, 506]
]

vis = img.copy()
cv2.polylines(vis, [np.array(poly_splinter)], True, (0, 165, 255), 2)
cv2.imwrite('data/real_user_uploads/test_splinter_exact.png', vis)
print("Saved test_splinter_exact.png")
