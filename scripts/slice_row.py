import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# In full_image_grid.png, look at the bottom row (y=700..800):
# From left to right:
# 1) At x=175..240, y=700..770: Blue bead! Let's check center:
# 2) Then around x=350..400? Wait, look at the red dot in full_image_grid:
# Look between x=300 and x=400 or x=400 and x=500?
# In full_image_grid.png, the grid lines are marked at x=100, 200, 300, 400, 500, 600, 700, 800, 900, 1000...
# Let's crop y=680..780 from x=300 to x=800 in 100px slices:

for x_start in range(300, 800, 100):
    slice_img = img[680:780, x_start:x_start+100]
    cv2.imwrite(f'data/real_user_uploads/slice_{x_start}.png', slice_img)
    print(f"Saved slice_{x_start}")
