import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# In verify_top_sphere.png:
# The crop starts at y=70, x=710.
# The sphere is in the top-left of the crop!
# Let's find the circle with Hough on the top-left:
roi = img[20:180, 700:840]
gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
circles = cv2.HoughCircles(gray, cv2.HOUGH_GRADIENT, 1, 20, param1=40, param2=20, minRadius=40, maxRadius=60)
if circles is not None:
    c = circles[0][0]
    actual_top_cx = 700 + int(c[0])
    actual_top_cy = 20 + int(c[1])
    actual_top_r = int(c[2])
    print(f"ACTUAL TOP SPHERE: cx={actual_top_cx}, cy={actual_top_cy}, r={actual_top_r}")
    
    # Test on crop:
    vis = roi.copy()
    cv2.circle(vis, (int(c[0]), int(c[1])), actual_top_r, (0, 255, 0), 2)
    cv2.imwrite('data/real_user_uploads/actual_top_verified.png', vis)
else:
    print("Failed to find circle")
