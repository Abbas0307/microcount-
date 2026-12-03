import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# In test_splinter_lock.png:
# It's at [1158, 493]... It sits right on the top-right edge of the splinter.
# It just needs to be shifted down-right slightly:
# dx = +14, dy = +14, width = 16:
poly_splinter = [
    [1172, 507], [1280, 612], [1266, 626], [1158, 521]
]

vis = img.copy()
cv2.polylines(vis, [np.array(poly_splinter)], True, (0, 165, 255), 2)
cv2.imwrite('data/real_user_uploads/test_splinter_perfect_hit.png', vis)
print("Saved test_splinter_perfect_hit.png")
