import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# In test_splinter_exact2.png:
# It starts at (1174, 528).
# But the upper end of that glass needle begins at (1178, 470) to (1282, 606)!
# And look at the angle: from (1180, 480) down to (1275, 595).
poly_splinter = [
    [1180, 480], [1288, 590], [1274, 604], [1166, 494]
]

vis = img.copy()
cv2.polylines(vis, [np.array(poly_splinter)], True, (0, 165, 255), 2)
cv2.imwrite('data/real_user_uploads/test_splinter_final_shot.png', vis)
print("Saved test_splinter_final_shot.png")
