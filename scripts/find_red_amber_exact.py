import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# In full_image_grid:
# Look along y=700..800:
# Blue bead is around x=200..250, y=700..750.
# Red bead is around x=560? Let's check x=500..600, y=700..800!
# Amber bead is around x=900? Let's check!

crop_red = img[700:780, 520:620]
cv2.imwrite('data/real_user_uploads/actual_red_bead.png', crop_red)

crop_amber = img[720:800, 880:960]
cv2.imwrite('data/real_user_uploads/actual_amber_bead.png', crop_amber)

# Let's locate the red bead by color thresholding!
# Red in BGR: high R, low G, low B
b, g, r = img[:,:,0].astype(float), img[:,:,1].astype(float), img[:,:,2].astype(float)
red_mask = (r - g > 40) & (r - b > 40) & (r > 100)
ys, xs = np.where(red_mask)
if len(xs) > 0:
    print(f"Red pixels found! Centroid: x={np.mean(xs):.1f}, y={np.mean(ys):.1f}, count={len(xs)}")
    min_x, max_x = np.min(xs), np.max(xs)
    min_y, max_y = np.min(ys), np.max(ys)
    print(f"Red bbox: x=[{min_x}, {max_x}], y=[{min_y}, {max_y}]")
else:
    print("No red pixels found with threshold 40!")
