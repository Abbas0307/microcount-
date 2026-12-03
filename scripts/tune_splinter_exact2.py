import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# In test_splinter_aligned_real.png:
# The splinter starts right at (1172, 526) and ends at (1275, 608).
# Width is ~14px.
# Let's adjust:
poly_splinter = [
    [1174, 528], [1282, 606], [1270, 620], [1162, 542]
]

vis = img.copy()
cv2.polylines(vis, [np.array(poly_splinter)], True, (0, 165, 255), 2)
cv2.imwrite('data/real_user_uploads/test_splinter_exact2.png', vis)
print("Saved test_splinter_exact2.png")
