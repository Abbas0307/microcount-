import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# In test_splinter_final_shot.png:
# The splinter is along the line from top-left (1135, 470) to bottom-right (1260, 585)!
# The box in test_splinter_final_shot is shifted down-right by dx=+45, dy=+10!
# Let's shift dx = -40, dy = -5:
poly_splinter = [
    [1140, 475], [1248, 580], [1234, 594], [1126, 489]
]

vis = img.copy()
cv2.polylines(vis, [np.array(poly_splinter)], True, (0, 165, 255), 2)
cv2.imwrite('data/real_user_uploads/test_splinter_perfect4.png', vis)
print("Saved test_splinter_perfect4.png")
