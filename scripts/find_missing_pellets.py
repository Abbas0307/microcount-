#!/usr/bin/env python3
"""
Map screenshot pixel positions → original image coordinates.
Screenshot canvas: image appears at approximately (155,131) in the screenshot,
rendered at scale such that 760px wide display = 1448px original → scale ≈ 0.525.

This script uses Hough circles to find ALL actual pellet-candidate spheres 
in the original 1448x1086 image that are NOT yet in the detection list.
"""
import cv2
import numpy as np
import math

img_path = 'data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png'
img = cv2.imread(img_path)
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
h, w = gray.shape

# Already detected pellet centers (cx, cy, r)
known = [
    (788, 146, 54),   # top clear
    (964, 831, 48),   # mid-right clear
    (228, 739, 44),   # blue bead
    (417, 710, 18),   # red bead
    (678, 757, 22),   # amber bead
    (123, 984, 43),   # lower-left clear
    (1365, 873, 53),  # lower-right clear
]

def is_known(cx, cy, r, known, dist_thresh=60):
    for kx, ky, kr in known:
        if math.hypot(cx - kx, cy - ky) < dist_thresh:
            return True
    return False

# Run Hough circles with broad params
blurred = cv2.GaussianBlur(gray, (5, 5), 1.5)
circles = cv2.HoughCircles(
    blurred, cv2.HOUGH_GRADIENT,
    dp=1.1, minDist=35,
    param1=50, param2=22,
    minRadius=12, maxRadius=65
)

candidates = []
if circles is not None:
    for circ in circles[0]:
        cx, cy, rad = int(circ[0]), int(circ[1]), int(circ[2])
        if cx - rad < 3 or cy - rad < 3 or cx + rad > w - 3 or cy + rad > h - 3:
            continue
        if is_known(cx, cy, rad, known, 60):
            continue
        
        # Check specular highlight or chromatic saturation
        mask_in = np.zeros_like(gray)
        cv2.circle(mask_in, (cx, cy), rad, 255, -1)
        pixels_in = gray[mask_in > 0]
        if pixels_in.size == 0:
            continue
        max_in = int(np.max(pixels_in))
        mean_in = float(np.mean(pixels_in))
        
        patch_hsv = hsv[max(0, cy-rad):min(h, cy+rad), max(0, cx-rad):min(w, cx+rad)]
        sat_max = int(np.max(patch_hsv[:, :, 1])) if patch_hsv.size > 0 else 0
        
        is_specular = (max_in >= 165 and (max_in - mean_in) >= 30)
        is_chromatic = (sat_max >= 100)
        
        if is_specular or is_chromatic:
            candidates.append((cx, cy, rad, max_in, mean_in, sat_max, 'specular' if is_specular else 'chromatic'))

print(f"Found {len(candidates)} new pellet candidates:")
for c in sorted(candidates, key=lambda x: x[1]):
    cx, cy, r, mx, mn, sat, typ = c
    print(f"  cx={cx:4d} cy={cy:4d} r={r:2d}  max={mx} mean={mn:.0f} sat={sat} [{typ}]")

# Draw them on image
vis = img.copy()
for kx, ky, kr in known:
    cv2.circle(vis, (kx, ky), kr, (0, 220, 0), 2)
    cv2.putText(vis, 'KNOWN', (kx-20, ky-kr-5), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 220, 0), 1)

for cx, cy, r, mx, mn, sat, typ in candidates:
    cv2.circle(vis, (cx, cy), r, (0, 0, 255), 2)
    cv2.putText(vis, f'{typ}', (cx-20, cy-r-5), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)

cv2.imwrite('data/real_user_uploads/hough_new_pellets.png', vis)
print("Saved hough_new_pellets.png")
