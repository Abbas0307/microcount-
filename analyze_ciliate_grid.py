import cv2
import numpy as np

img = cv2.imread('C:/Users/HP/Downloads/WhatsApp Image 2026-11-14 at 1.15.14 PM.jpeg')
# In region X: 750..1150, Y: 450..750:
crop = img[450:750, 750:1150].copy()

# Look at the screenshot media_1794828917970_e6866955.jpg:
# In the screenshot, look at the green mask on the ciliate:
# The green mask is an oval with center around X: 960, Y: 570.
# BUT LOOK AT THE ACTUAL ORGANISM IN THE CROP:
# Where is the organism?
# There is an oval body with ribs/striae, and below/right of it are long radiating bristles (cilia/spines)!
# Let's find its exact outline:
gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)

# Let's draw grid lines on crop and save it so we can examine the exact coordinates!
for x in range(0, 400, 25):
    cv2.line(crop, (x, 0), (x, 300), (255, 0, 0), 1)
    cv2.putText(crop, str(750+x), (x+1, 15), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (255, 255, 255), 1)
for y in range(0, 300, 25):
    cv2.line(crop, (0, y), (400, y), (255, 0, 0), 1)
    cv2.putText(crop, str(450+y), (2, y-2), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (255, 255, 255), 1)

cv2.imwrite('ciliate_grid_analysis.png', crop)
print("Saved ciliate_grid_analysis.png")
