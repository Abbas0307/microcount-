import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')
h, w = img.shape[:2]

# Let's create an annotated full image with 100px grid to spot EVERY SINGLE unboxed particle
vis = img.copy()
for x in range(0, w, 100):
    cv2.line(vis, (x, 0), (x, h), (255, 100, 0), 1)
    cv2.putText(vis, str(x), (x + 2, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 100, 0), 1)
for y in range(0, h, 100):
    cv2.line(vis, (0, y), (w, y), (255, 100, 0), 1)
    cv2.putText(vis, str(y), (5, y + 25), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 100, 0), 1)

cv2.imwrite('data/real_user_uploads/full_image_grid.png', vis)
print("Saved full_image_grid.png")
