import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# In full_image_grid.png, around y=800..950:
# Near bottom right corner:
# We see a clear bead around x=1380, y=827... Wait, look at the big clear sphere at x=1365, y=873?
# In full_image_grid: Look at x=1300..1448, y=800..950:
roi_br = img[800:950, 1300:1448]
cv2.imwrite('data/real_user_uploads/br_region.png', roi_br)

# Also let's look at the lower left corner (x=0..250, y=900..1086):
roi_bl = img[900:1086, 0:250]
cv2.imwrite('data/real_user_uploads/bl_region.png', roi_bl)

# Also let's look at the top sphere at (788, 146):
roi_top = img[70:220, 710:860]
cv2.imwrite('data/real_user_uploads/top_region.png', roi_top)
