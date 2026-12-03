import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# In verify_amb_real:
# Circle was at cx=964, cy=831, r=46.
# It's slightly too high and slightly too right.
# Let's shift: cx ≈ 960, cy ≈ 838, r ≈ 46
roi_amb = img[780:890, 900:1020].copy()
cv2.circle(roi_amb, (960 - 900, 838 - 780), 46, (0, 255, 0), 2)
cv2.imwrite('data/real_user_uploads/verify_amb_exact.png', roi_amb)
