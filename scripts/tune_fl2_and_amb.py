import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# In verify_fl2_perfect:
# Circle center is at (25, 620). Let's shift it left: cx ≈ -5, cy ≈ 602, r ≈ 47
roi_fl2 = img[540:660, 0:90].copy()
cv2.circle(roi_fl2, (0, 602 - 540), 45, (0, 255, 0), 2)
cv2.imwrite('data/real_user_uploads/verify_fl2_perfect2.png', roi_fl2)

# Also let's check the amber bead:
roi_amb = img[720:820, 900:990].copy()
# Looking at roi_mid_right.png: the yellow bead is centered at x ≈ 954, y ≈ 768, radius ≈ 32
cv2.circle(roi_amb, (954 - 900, 768 - 720), 32, (0, 255, 0), 2)
cv2.imwrite('data/real_user_uploads/verify_amb_perfect.png', roi_amb)
