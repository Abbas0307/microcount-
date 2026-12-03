import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# In test_splinter_aligned.png:
# It's parallel but shifted up-left by ~15px.
# Let's shift it +12 in x, +12 in y:
poly_splinter = [
    [1160, 494], [1294, 602], [1284, 614], [1150, 506]
]

vis = img.copy()
cv2.polylines(vis, [np.array(poly_splinter)], True, (0, 165, 255), 2)
cv2.imwrite('data/real_user_uploads/test_splinter_flawless.png', vis)
print("Saved test_splinter_flawless.png")
