import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# In test_splinter_flawless.png:
# The splinter lies right on the line connecting (1152, 510) to (1265, 595)!
# Let's adjust:
poly_splinter = [
    [1142, 498], [1268, 590], [1258, 604], [1132, 512]
]

vis = img.copy()
cv2.polylines(vis, [np.array(poly_splinter)], True, (0, 165, 255), 2)
cv2.imwrite('data/real_user_uploads/test_splinter_target.png', vis)
print("Saved test_splinter_target.png")
