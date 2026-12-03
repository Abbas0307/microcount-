import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# Let's inspect the left-mid region where obvious beads were unboxed in the screenshot!
# In the screenshot, looking at the left side of the blue fibre and triangular film:
# At the far left edge, midway down (around y=500..650):
# Bead 1: Big clear glass bead around (x=115, y=550) or (x=66, y=541) or (x=120, y=560)?
# Let's crop x: 0..300, y: 400..800 and save with grid lines every 50 px!

crop = img[400:800, 0:300].copy()
for x in range(0, 300, 50):
    cv2.line(crop, (x, 0), (x, 400), (255, 0, 0), 1)
    cv2.putText(crop, str(x), (x + 2, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 0, 0), 1)
for y in range(0, 400, 50):
    cv2.line(crop, (0, y), (300, y), (255, 0, 0), 1)
    cv2.putText(crop, str(y + 400), (5, y + 15), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 0, 0), 1)

cv2.imwrite('data/real_user_uploads/left_region_grid.png', crop)

# Also let's inspect the lower-left bead near the bottom corner:
# Known: (123, 984, 43) is boxed in green at bottom left.
# What about between (123, 984) and (228, 739)?
# What about the red bead? (417, 710, 18) - is it boxed in the user's latest screenshot?
# In the user's screenshot, at the bottom:
# We see the lower-left clear bead boxed in green.
# Then a blue box around a small blue fragment (cand_014).
# Then a blue bead at (228, 739) boxed in green.
# BUT LOOK AT THE RED BEAD (around x=417, y=710)! IN THE USER'S SCREENSHOT, THE RED BEAD HAS NO BOX!
# Look at the user's screenshot: the red bead is a vivid red dot at (417, 710), totally UNBOXED!
# Why is the red bead unboxed in their screenshot?!
