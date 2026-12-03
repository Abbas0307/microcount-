import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# In test_splinter_engulfed.png:
# The splinter extends down to (1275, 620).
# The polygon covers it well! Let's just slightly lengthen the tip to (1152, 502):
poly_splinter = [
    [1156, 506], [1286, 594], [1268, 620], [1138, 532]
]

vis = img.copy()
cv2.polylines(vis, [np.array(poly_splinter)], True, (0, 165, 255), 2)
cv2.imwrite('data/real_user_uploads/test_splinter_final.png', vis)
print("Saved test_splinter_final.png")
