import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# In full_image_grid.png, looking at the grid lines:
# The blue bead is between x=200 and x=300 (specifically around x=228, y=739)
# Right next to the bottom tip of the triangular film:
# Wait! In full_image_grid.png, look at the bottom row of particles:
# Around x=550, y=750: There is a small round RED sphere!
# Let's crop x=520..580, y=720..780!
c_red = img[720:780, 520:580]
cv2.imwrite('data/real_user_uploads/test_red.png', c_red)

# Around x=900..950, y=750: There is a yellowish/amber sphere!
c_amber = img[740:800, 900:960]
cv2.imwrite('data/real_user_uploads/test_amber.png', c_amber)

# Around x=1300..1400, y=800..900: There is a lower-right clear sphere!
c_lr = img[800:900, 1300:1400]
cv2.imwrite('data/real_user_uploads/test_lr.png', c_lr)

# What is at (417, 710) where the old code placed the red bead?!
c_old_red = img[690:730, 400:440]
cv2.imwrite('data/real_user_uploads/test_old_red.png', c_old_red)
