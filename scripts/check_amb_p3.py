import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# In verify_amb_exact.png:
# Circle was at cx=960, cy=838, r=46.
# It is slightly low-right compared to the amber sphere.
# Let's shift left and up: cx = 952, cy = 829, r = 40
roi_amb = img[780:880, 900:1000].copy()
cv2.circle(roi_amb, (952 - 900, 829 - 780), 38, (0, 255, 0), 2)
cv2.imwrite('data/real_user_uploads/verify_amb_perfect3.png', roi_amb)
