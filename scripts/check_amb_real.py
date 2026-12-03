import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# In verify_amb_perfect.png:
# The yellow bead is at the bottom of the crop!
# Crop was y=720:820. The yellow bead is near y_crop = 110!
# So cy = 720 + 110 = 830!
# Let's verify cx ≈ 964, cy ≈ 830, radius ≈ 46
roi_amb = img[780:880, 910:1010].copy()
cv2.circle(roi_amb, (964 - 910, 831 - 780), 46, (0, 255, 0), 2)
cv2.imwrite('data/real_user_uploads/verify_amb_real.png', roi_amb)
