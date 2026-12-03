import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# In test_splinter_100.png:
# The splinter lies right between x=1180..1280, y=520..610.
# The upper line of the box matches the top edge of the splinter!
# But the splinter is wider and extends slightly down.
# Let's adjust the width and angle:
poly_splinter = [
    [1168, 514], [1286, 594], [1268, 620], [1150, 540]
]

vis = img.copy()
cv2.polylines(vis, [np.array(poly_splinter)], True, (0, 165, 255), 2)
cv2.imwrite('data/real_user_uploads/test_splinter_engulfed.png', vis)
print("Saved test_splinter_engulfed.png")
