import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# In test_splinter_bullseye_confirmed.png:
# It's at [1182, 517], [1290, 622]...
# Shift dx = +14, dy = +14:
poly_splinter = [
    [1196, 531], [1304, 636], [1290, 650], [1182, 545]
]

vis = img.copy()
cv2.polylines(vis, [np.array(poly_splinter)], True, (0, 165, 255), 2)
cv2.imwrite('data/real_user_uploads/test_splinter_dead_on.png', vis)
print("Saved test_splinter_dead_on.png")
