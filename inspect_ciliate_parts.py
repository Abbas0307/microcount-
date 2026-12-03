import cv2
import numpy as np

img = cv2.imread('zoom_ciliate_region.png')
# In this crop (Y: 450..750, X: 800..1150), shape is 300x350
# Let's inspect what objects are in this region:
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# Look at X: 800..950 vs X: 950..1150
# Where is the object with ribs?
# Where is the object with radiating white hairs?
# Let's find local contrast peaks and contours:
# Save two crops:
# Left half: X: 800..975 (local 0..175)
# Right half: X: 975..1150 (local 175..350)
cv2.imwrite('zoom_ciliate_left.png', img[:, 0:180])
cv2.imwrite('zoom_ciliate_right.png', img[:, 160:350])

print("Saved left and right halves of ciliate region!")
