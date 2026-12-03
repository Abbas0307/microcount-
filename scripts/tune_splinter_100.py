import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# In test_splinter_exact.png:
# It's at [1154, 492], [1282, 582]...
# It is parallel to the splinter, but shifted slightly up-left (perpendicularly).
# The line of the splinter is at:
# top: (1165, 510)
# bottom: (1265, 595)
# Let's shift dx = +10, dy = +18:
poly_splinter = [
    [1164, 510], [1292, 600], [1282, 614], [1154, 524]
]

vis = img.copy()
cv2.polylines(vis, [np.array(poly_splinter)], True, (0, 165, 255), 2)
cv2.imwrite('data/real_user_uploads/test_splinter_100.png', vis)
print("Saved test_splinter_100.png")
