import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# 1. Top Clear Sphere:
# We found cx=758, cy=88, r=58. Let's fine-tune:
# In actual_top_verified.png, the circle center is at (758, 88), r=58. Fits like a glove!
top_sphere = (758, 88, 56)

# 2. Mid-Left Clear Sphere 1:
# Let's verify on crop:
roi_ml1 = img[505:605, 70:170].copy()
cv2.circle(roi_ml1, (119 - 70, 554 - 505), 45, (0, 255, 0), 2)
cv2.imwrite('data/real_user_uploads/verify_ml1.png', roi_ml1)

# 3. Far-Left Edge Clear Sphere 2:
roi_fl2 = img[560:670, 0:70].copy()
# It's at x=11, y=616, r=41
cv2.circle(roi_fl2, (11, 616 - 560), 41, (0, 255, 0), 2)
cv2.imwrite('data/real_user_uploads/verify_fl2.png', roi_fl2)

# 4. Real Red Pellet:
roi_red = img[750:830, 520:600].copy()
# Verified: cx=556, cy=788, r=16
cv2.circle(roi_red, (556 - 520, 788 - 750), 16, (0, 0, 255), 2)
cv2.imwrite('data/real_user_uploads/verify_red.png', roi_red)

# 5. Real Amber Pellet:
roi_amb = img[730:810, 915:985].copy()
# Hough gave cx=948, cy=770, r=28
cv2.circle(roi_amb, (948 - 915, 770 - 730), 28, (0, 200, 255), 2)
cv2.imwrite('data/real_user_uploads/verify_amb.png', roi_amb)

# 6. Blue Pellet:
roi_blue = img[690:790, 180:280].copy()
# cx=228, cy=739, r=42
cv2.circle(roi_blue, (228 - 180, 739 - 690), 42, (255, 0, 0), 2)
cv2.imwrite('data/real_user_uploads/verify_blue.png', roi_blue)

# 7. Lower-Left Clear Sphere:
roi_ll = img[930:1040, 70:180].copy()
# cx=123, cy=984, r=41
cv2.circle(roi_ll, (123 - 70, 984 - 930), 41, (0, 255, 0), 2)
cv2.imwrite('data/real_user_uploads/verify_ll.png', roi_ll)

# 8. Lower-Right Clear Sphere:
roi_lr = img[810:930, 1310:1430].copy()
# cx=1369, cy=870, r=53
cv2.circle(roi_lr, (1369 - 1310, 870 - 810), 53, (0, 255, 0), 2)
cv2.imwrite('data/real_user_uploads/verify_lr.png', roi_lr)

print("Saved all sphere verification crops.")
