import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# In test_splinter_bullseye.png:
# The splinter is along the line from (1148, 480) to (1262, 588)!
# Current box was: [[1125, 485], [1253, 575], [1243, 589], [1115, 499]]
# With dx = +14, dy = -5:
poly_splinter = [
    [1139, 480], [1267, 570], [1257, 584], [1129, 494]
]

vis = img.copy()
cv2.polylines(vis, [np.array(poly_splinter)], True, (0, 165, 255), 2)
cv2.imwrite('data/real_user_uploads/test_splinter_perfect3.png', vis)
print("Saved test_splinter_perfect3.png")
