import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# 1. Left-mid sphere 1:
# In left_region_grid.png, around x=115, y=560
roi1 = img[510:610, 65:165]
gray1 = cv2.cvtColor(roi1, cv2.COLOR_BGR2GRAY)
c1 = cv2.HoughCircles(gray1, cv2.HOUGH_GRADIENT, 1, 20, param1=50, param2=20, minRadius=35, maxRadius=55)
if c1 is not None:
    print(f"Left-mid sphere 1: cx={65 + int(c1[0][0][0])}, cy={510 + int(c1[0][0][1])}, r={int(c1[0][0][2])}")
else:
    print("Hough 1 failed")

# 2. Left-mid sphere 2 (partial sphere at left edge):
# In left_region_grid.png, around x=20, y=600
roi2 = img[550:660, 0:80]
gray2 = cv2.cvtColor(roi2, cv2.COLOR_BGR2GRAY)
c2 = cv2.HoughCircles(gray2, cv2.HOUGH_GRADIENT, 1, 20, param1=50, param2=15, minRadius=30, maxRadius=55)
if c2 is not None:
    print(f"Left edge sphere 2: cx={int(c2[0][0][0])}, cy={550 + int(c2[0][0][1])}, r={int(c2[0][0][2])}")
else:
    print("Hough 2 failed")

# 3. Lower-right sphere:
# In full_image_grid.png, around x=1380, y=830
roi3 = img[800:870, 1340:1420]
gray3 = cv2.cvtColor(roi3, cv2.COLOR_BGR2GRAY)
c3 = cv2.HoughCircles(gray3, cv2.HOUGH_GRADIENT, 1, 20, param1=50, param2=15, minRadius=30, maxRadius=50)
if c3 is not None:
    print(f"Lower-right sphere: cx={1340 + int(c3[0][0][0])}, cy={800 + int(c3[0][0][1])}, r={int(c3[0][0][2])}")
else:
    print("Hough 3 failed")
