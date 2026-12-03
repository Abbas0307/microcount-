import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# In verify_amb_perfect3.png:
# Amber sphere is at center of green circle?
# The green circle is at (952 - 900, 829 - 780) = (52, 49).
# Center of the yellow bead is at x_crop ≈ 52, y_crop ≈ 52.
# So cx = 952, cy = 832, radius r = 36!
roi_amb = img[780:880, 900:1000].copy()
cv2.circle(roi_amb, (952 - 900, 832 - 780), 36, (0, 255, 0), 2)
cv2.imwrite('data/real_user_uploads/verify_amb_flawless.png', roi_amb)
