import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# In test_splinter_target.png:
# Almost right on top! It just needs to be shifted down-right slightly:
# Let's do:
poly_splinter = [
    [1148, 508], [1276, 598], [1266, 612], [1138, 522]
]

vis = img.copy()
cv2.polylines(vis, [np.array(poly_splinter)], True, (0, 165, 255), 2)
cv2.imwrite('data/real_user_uploads/test_splinter_dead_center.png', vis)
print("Saved test_splinter_dead_center.png")
