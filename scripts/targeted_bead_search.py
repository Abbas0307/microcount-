#!/usr/bin/env python3
"""
Draw all currently detected particles AND do a targeted Hough search
in specific regions to find the visible-but-undetected spheres.
Saves visual diagnostic with markers.
"""
import cv2
import numpy as np
import math

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
h, w = gray.shape

# Already detected
known = [
    (788, 146, 54),   # cand_003 top clear
    (964, 831, 48),   # cand_004 mid-right
    (228, 739, 44),   # cand_006 blue
    (417, 710, 18),   # cand_009 red
    (678, 757, 22),   # cand_011 amber
    (123, 984, 43),   # cand_005 lower-left
    (1365, 873, 53),  # cand_007 lower-right
]

# Targeted search regions (ROI) for missing beads visible in screenshot
# Regions identified from visual inspection of screenshot
search_regions = [
    # (x1, y1, x2, y2, description)
    (0,   400,  200,  700,  "left-mid column"),    # left side unboxed beads
    (0,   700,  200, 1086,  "left-lower column"),
    (0,     0,  200,  400,  "left-top column"),
    (1200, 600, 1448, 1086, "right-lower column"),
    (600,  800, 1200, 1086, "lower-mid area"),
    (200,  800,  600, 1086, "lower-left-mid area"),
]

vis = img.copy()

# Draw known detections in green
for cx, cy, r in known:
    cv2.circle(vis, (cx, cy), r, (0, 200, 0), 2)
    cv2.putText(vis, 'DETECTED', (cx - 30, cy - r - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 200, 0), 1)

def is_known(cx, cy, known, thresh=70):
    for kx, ky, _ in known:
        if math.hypot(cx - kx, cy - ky) < thresh:
            return True
    return False

new_beads = []

for rx1, ry1, rx2, ry2, rdesc in search_regions:
    roi_gray = gray[ry1:ry2, rx1:rx2]
    roi_hsv  = hsv[ry1:ry2, rx1:rx2]
    
    blurred = cv2.GaussianBlur(roi_gray, (5, 5), 1.5)
    circles = cv2.HoughCircles(
        blurred, cv2.HOUGH_GRADIENT,
        dp=1.1, minDist=35,
        param1=50, param2=18,
        minRadius=12, maxRadius=60
    )
    
    region_new = []
    if circles is not None:
        for c in circles[0]:
            lcx, lcy, lr = int(c[0]), int(c[1]), int(c[2])
            gcx = rx1 + lcx
            gcy = ry1 + lcy
            
            if gcx - lr < 3 or gcy - lr < 3 or gcx + lr > w - 3 or gcy + lr > h - 3:
                continue
            if is_known(gcx, gcy, known, 70):
                continue
            if is_known(gcx, gcy, new_beads, 50):
                continue
            
            # Validate: must have specular highlight or chromatic coloring
            mask_in = np.zeros_like(gray)
            cv2.circle(mask_in, (gcx, gcy), lr, 255, -1)
            px_in = gray[mask_in > 0]
            if px_in.size == 0:
                continue
            
            max_in = int(np.max(px_in))
            mean_in = float(np.mean(px_in))
            
            ph = roi_hsv[max(0,lcy-lr):min(ry2-ry1, lcy+lr), max(0,lcx-lr):min(rx2-rx1, lcx+lr)]
            sat_max = int(np.max(ph[:, :, 1])) if ph.size > 0 else 0
            
            # Strict bead criteria:
            # 1. Specular: max brightness >= 170 and bright vs mean difference >= 40
            # 2. OR clearly chromatic (saturated color, not membrane)
            # 3. Must NOT be very dark (membrane pores are dark)
            is_specular = (max_in >= 165 and (max_in - mean_in) >= 40)
            is_chromatic = (sat_max >= 150 and mean_in >= 55)
            
            if is_specular or is_chromatic:
                # Additional check: circular bright region (not elongated membrane)
                mask_check = np.zeros_like(gray)
                cv2.circle(mask_check, (gcx, gcy), max(1, lr - 3), 255, -1)
                inner_px = gray[mask_check > 0]
                inner_mean = float(np.mean(inner_px)) if inner_px.size > 0 else 0
                
                # Pores are DARK in center, beads are BRIGHT
                if inner_mean < 40:
                    continue  # Skip dark-center pores
                
                new_beads.append((gcx, gcy, lr))
                region_new.append((gcx, gcy, lr, max_in, mean_in, sat_max))
    
    if region_new:
        print(f"\nRegion [{rdesc}]: {len(region_new)} new candidates")
        for gcx, gcy, lr, mx, mn, sat in region_new:
            print(f"  cx={gcx:4d} cy={gcy:4d} r={lr:2d} max={mx} mean={mn:.0f} sat={sat}")
            cv2.circle(vis, (gcx, gcy), lr, (0, 0, 255), 2)
            cv2.putText(vis, f'NEW({gcx},{gcy})', (gcx - 20, gcy - lr - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.3, (0, 0, 255), 1)

cv2.imwrite('data/real_user_uploads/targeted_search_result.png', vis)
print(f"\nTotal new candidates found: {len(new_beads)}")
print("Saved: targeted_search_result.png")
