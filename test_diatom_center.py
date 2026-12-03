import cv2
import numpy as np

img = cv2.imread('C:/Users/HP/Downloads/WhatsApp Image 2026-11-14 at 1.15.14 PM.jpeg')
# In region X: 160..300, Y: 590..730:
crop = img[590:730, 160:300]
gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)

# The centric diatom is a distinct circular silica disc with bright rim and radial spokes
edges = cv2.Canny(gray, 30, 90)
# Hough circle for exact center and radius
circles = cv2.HoughCircles(edges, cv2.HOUGH_GRADIENT, 1, 20, param1=40, param2=20, minRadius=40, maxRadius=60)
if circles is not None:
    for c in circles[0]:
        print(f"Hough circle: local=({c[0]:.1f}, {c[1]:.1f}, r={c[2]:.1f}), global=({160+c[0]:.1f}, {590+c[1]:.1f}, r={c[2]:.1f})")

# Let's inspect the visual fit of radius 48 at (242, 662)
# In crop, (242, 662) is local (82, 72)
ann = crop.copy()
cv2.circle(ann, (82, 72), 48, (0, 255, 0), 2)
# What about (240, 658)?
cv2.circle(ann, (80, 68), 46, (0, 0, 255), 2)
cv2.imwrite('diatom_center_test.png', ann)
print("Saved diatom_center_test.png!")
