import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# 1. Red sphere center & radius:
# In bottom_strip.png, it spans x: ~530 to ~570, y: ~750 to ~790
red_roi = img[740:800, 520:580]
# Find red centroid:
b, g, r = red_roi[:,:,0].astype(float), red_roi[:,:,1].astype(float), red_roi[:,:,2].astype(float)
mask = (r - g > 30) & (r - b > 30)
ys, xs = np.where(mask)
red_cx = 520 + int(np.mean(xs))
red_cy = 740 + int(np.mean(ys))
red_r = int((np.max(xs) - np.min(xs) + np.max(ys) - np.min(ys)) / 4)
print(f"RED BEAD: cx={red_cx}, cy={red_cy}, r={red_r}")

# 2. Amber sphere center & radius:
# In bottom_strip.png, it is at x: ~930..970, y: ~750..790
amber_roi = img[740:800, 920:980]
# In amber, R and G are high, B is low:
b, g, r = amber_roi[:,:,0].astype(float), amber_roi[:,:,1].astype(float), amber_roi[:,:,2].astype(float)
mask_a = (r > 120) & (g > 120) & (b < 80)
ys, xs = np.where(mask_a)
if len(xs) > 0:
    amber_cx = 920 + int(np.mean(xs))
    amber_cy = 740 + int(np.mean(ys))
    amber_r = int((np.max(xs) - np.min(xs) + np.max(ys) - np.min(ys)) / 4)
    print(f"AMBER BEAD: cx={amber_cx}, cy={amber_cy}, r={amber_r}")
else:
    print("Amber mask failed, checking manually...")

# Let's check the amber bead using intensity profile:
gray_a = cv2.cvtColor(amber_roi, cv2.COLOR_BGR2GRAY)
circles_a = cv2.HoughCircles(gray_a, cv2.HOUGH_GRADIENT, 1, 20, param1=50, param2=15, minRadius=15, maxRadius=30)
if circles_a is not None:
    c = circles_a[0][0]
    print(f"Hough Amber: cx={920 + int(c[0])}, cy={740 + int(c[1])}, r={int(c[2])}")
