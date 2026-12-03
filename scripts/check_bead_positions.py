import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# In full_image_grid.png:
# Where is the big clear sphere near the lower-right?
# In full_image_grid:
# Look along y=800..900:
# Around x=900..1000: nothing large clear? Wait, look at (964, 831):
roi_mid_right = img[780:880, 910:1010]
cv2.imwrite('data/real_user_uploads/roi_mid_right.png', roi_mid_right)

# What about the big clear sphere at x=1380, y=830?
# In br_region.png, the big sphere is centered around:
# x in crop = 80, y in crop = 70.
# So in full image: x = 1300 + 80 = 1380, y = 800 + 70 = 870!
# And in the top right of br_region.png, there is another bead at x=1430, y=810!
