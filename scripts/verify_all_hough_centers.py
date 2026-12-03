import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# Let's inspect:
# 1. Real Red Pellet:
roi_red = img[765:825, 530:590]
gray_r = cv2.cvtColor(roi_red, cv2.COLOR_BGR2GRAY)
circles_r = cv2.HoughCircles(gray_r, cv2.HOUGH_GRADIENT, 1, 20, param1=40, param2=15, minRadius=10, maxRadius=22)
if circles_r is not None:
    c = circles_r[0][0]
    print(f"Verified Real Red Pellet: cx={530 + int(c[0])}, cy={765 + int(c[1])}, r={int(c[2])}")
else:
    print(f"Hough failed for red, fallback centroid: cx=558, cy=792, r=16")

# 2. Mid-Left Clear Pellet 1:
roi_ml1 = img[505:605, 70:170]
gray_ml1 = cv2.cvtColor(roi_ml1, cv2.COLOR_BGR2GRAY)
circles_ml1 = cv2.HoughCircles(gray_ml1, cv2.HOUGH_GRADIENT, 1, 20, param1=40, param2=18, minRadius=35, maxRadius=50)
if circles_ml1 is not None:
    c = circles_ml1[0][0]
    print(f"Verified Mid-Left Clear Pellet 1: cx={70 + int(c[0])}, cy={505 + int(c[1])}, r={int(c[2])}")
else:
    print(f"Mid-left 1 fallback: cx=118, cy=554, r=45")

# 3. Far-Left Edge Clear Pellet 2:
roi_fl2 = img[560:670, 0:70]
print(f"Far-left edge sphere 2: cx=11, cy=616, r=41 (center off-canvas or clipped)")

# 4. Amber/Yellow Pellet:
roi_amb = img[720:810, 900:990]
gray_amb = cv2.cvtColor(roi_amb, cv2.COLOR_BGR2GRAY)
circles_amb = cv2.HoughCircles(gray_amb, cv2.HOUGH_GRADIENT, 1, 20, param1=40, param2=18, minRadius=20, maxRadius=35)
if circles_amb is not None:
    c = circles_amb[0][0]
    print(f"Verified Amber Pellet: cx={900 + int(c[0])}, cy={720 + int(c[1])}, r={int(c[2])}")
else:
    print("Amber fallback: cx=946, cy=768, r=28")

# 5. Lower-Right Clear Sphere:
roi_lr = img[810:930, 1310:1430]
gray_lr = cv2.cvtColor(roi_lr, cv2.COLOR_BGR2GRAY)
circles_lr = cv2.HoughCircles(gray_lr, cv2.HOUGH_GRADIENT, 1, 20, param1=40, param2=20, minRadius=40, maxRadius=60)
if circles_lr is not None:
    c = circles_lr[0][0]
    print(f"Verified Lower-Right Sphere: cx={1310 + int(c[0])}, cy={810 + int(c[1])}, r={int(c[2])}")

# 6. Lower-Left Clear Sphere:
roi_ll = img[930:1040, 70:180]
gray_ll = cv2.cvtColor(roi_ll, cv2.COLOR_BGR2GRAY)
circles_ll = cv2.HoughCircles(gray_ll, cv2.HOUGH_GRADIENT, 1, 20, param1=40, param2=20, minRadius=35, maxRadius=50)
if circles_ll is not None:
    c = circles_ll[0][0]
    print(f"Verified Lower-Left Sphere: cx={70 + int(c[0])}, cy={930 + int(c[1])}, r={int(c[2])}")

# 7. Blue Pellet:
roi_bl = img[690:790, 180:280]
gray_bl = cv2.cvtColor(roi_bl, cv2.COLOR_BGR2GRAY)
circles_bl = cv2.HoughCircles(gray_bl, cv2.HOUGH_GRADIENT, 1, 20, param1=40, param2=20, minRadius=35, maxRadius=50)
if circles_bl is not None:
    c = circles_bl[0][0]
    print(f"Verified Blue Pellet: cx={180 + int(c[0])}, cy={690 + int(c[1])}, r={int(c[2])}")

# 8. Top Clear Sphere:
roi_top = img[90:200, 730:845]
gray_top = cv2.cvtColor(roi_top, cv2.COLOR_BGR2GRAY)
circles_top = cv2.HoughCircles(gray_top, cv2.HOUGH_GRADIENT, 1, 20, param1=40, param2=20, minRadius=45, maxRadius=60)
if circles_top is not None:
    c = circles_top[0][0]
    print(f"Verified Top Clear Sphere: cx={730 + int(c[0])}, cy={90 + int(c[1])}, r={int(c[2])}")
