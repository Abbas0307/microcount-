#!/usr/bin/env python3
"""
Targeted missing particle finder.
Maps screenshot pixel positions to original image coordinates and 
verifies each manually-identified candidate region.

Screenshot analysis:
- Canvas origin in screenshot: approximately (155, 125) pixels from top-left of screenshot
- Canvas display size: ~760x595 px (770x670 total image area in screenshot)
- Original image: 1448x1086
- Scale: 760/1448 ≈ 0.525 (x), 595/1086 ≈ 0.548 (y)

Identified UNBOXED particles in screenshot (screen coords relative to screenshot image):
1. Left large clear sphere: ~(50, 440) screen → img coords
2. Left cluster small beads: ~(70, 550), (80, 590)
3. Bottom left beads: ~(85, 625), (100, 650)
4. Lower-right large sphere: ~(760, 580) right edge
5. Additional scattered beads in lower-middle
"""
import cv2
import numpy as np
import math

img_path = 'data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png'
img = cv2.imread(img_path)
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
h, w = gray.shape

# Screenshot canvas parameters (measured from screenshot)
# The screenshot shows the image starting at ~(155, 125) in the JPEG
# Canvas fills ~760x595 px area
SCR_ORIGIN_X = 155   # screenshot px where image left edge starts
SCR_ORIGIN_Y = 125   # screenshot px where image top edge starts
SCR_W = 760          # canvas display width in screenshot
SCR_H = 595          # canvas display height in screenshot
SCALE_X = w / SCR_W  # 1448/760 = 1.905
SCALE_Y = h / SCR_H  # 1086/595 = 1.825

def scr_to_img(sx, sy):
    """Convert screenshot pixel to original image pixel."""
    # Subtract the screenshot's canvas origin first
    # Then multiply by scale
    ix = (sx - SCR_ORIGIN_X) * SCALE_X
    iy = (sy - SCR_ORIGIN_Y) * SCALE_Y
    return int(ix), int(iy)

def verify_bead(img, gray, hsv, cx, cy, search_r=30):
    """
    Find the best-fit circle center in a local region around (cx, cy).
    Returns (best_cx, best_cy, best_r, is_valid) based on radial gradient.
    """
    h, w = gray.shape
    roi_x1 = max(0, cx - search_r)
    roi_y1 = max(0, cy - search_r)
    roi_x2 = min(w, cx + search_r)
    roi_y2 = min(h, cy + search_r)
    
    roi = gray[roi_y1:roi_y2, roi_x1:roi_x2]
    if roi.size == 0:
        return cx, cy, 15, False
    
    # Find brightest spot (specular highlight)
    max_val = int(np.max(roi))
    mean_val = float(np.mean(roi))
    
    roi_hsv = hsv[roi_y1:roi_y2, roi_x1:roi_x2]
    sat_max = int(np.max(roi_hsv[:, :, 1])) if roi_hsv.size > 0 else 0
    
    # Estimate circle bounds by finding bright region
    blurred_roi = cv2.GaussianBlur(roi, (3, 3), 1)
    circles = cv2.HoughCircles(
        blurred_roi, cv2.HOUGH_GRADIENT,
        dp=1.2, minDist=20,
        param1=40, param2=15,
        minRadius=8, maxRadius=search_r - 5
    )
    
    best_cx, best_cy, best_r = cx, cy, 15
    if circles is not None:
        # Pick closest to center
        best_dist = 999
        for c in circles[0]:
            lcx, lcy, lr = int(c[0]), int(c[1]), int(c[2])
            gcx = roi_x1 + lcx
            gcy = roi_y1 + lcy
            dist = math.hypot(gcx - cx, gcy - cy)
            if dist < best_dist:
                best_dist = dist
                best_cx, best_cy, best_r = gcx, gcy, lr
    
    is_specular = (max_val >= 155 and (max_val - mean_val) >= 25)
    is_chromatic = (sat_max >= 90)
    is_valid = is_specular or is_chromatic
    
    return best_cx, best_cy, best_r, is_valid

# Screenshot-identified unboxed particles (screenshot pixel coordinates)
# These are measured from the user's screenshot image
# The screenshot image itself is 820x760, the canvas starts at ~(38,120) in the screenshot
# and shows image at scale such that full 1448px = ~765px display
# Recalibrated: canvas origin in screenshot ~(38, 120), scale = 765/1448 = 0.528

# Let me use a simpler approach: estimate from the visible particles I can see
# The screenshot shows (Boxes mode, no labels visible):
# - Top clear sphere boxed at approx screen (430-490, 155-215) → img ~(788,146) ✓ already detected
# - Many left-side unboxed clear spheres

# Identified MISSING particles by visual inspection of screenshot:
# Using approx canvas origin at (38, 120) in screenshot, scale = 0.528

CANVAS_X = 38    # px
CANVAS_Y = 120   # px  
DISPLAY_SCALE = 765.0 / 1448.0  # ≈ 0.528

def scr2img(sx, sy):
    ix = (sx - CANVAS_X) / DISPLAY_SCALE
    iy = (sy - CANVAS_Y) / DISPLAY_SCALE
    return int(ix), int(iy)

# Visually identified unboxed particles in the screenshot:
# (screenshot pixel x, screenshot pixel y, description)
missing_candidates_scr = [
    # Left edge - clear spheres visible but no boxes
    (68,  422, "left-mid clear sphere 1"),    # large clear sphere left-center  
    (58,  490, "left clear sphere 2"),          # medium clear sphere left
    (63,  560, "left-lower clear sphere 3"),    # cluster left lower
    (90,  595, "left-bottom sphere 4"),          # near bottom left
    # Bottom area - additional beads
    (115, 640, "bottom-left extra bead"),
    # Lower-right edge
    (735, 583, "lower-right white bead cluster"),
    # Additional missing in mid area
    (285, 600, "mid-lower area bead"),
]

print("Converting screenshot positions to image coordinates:")
print("="*70)
for sx, sy, desc in missing_candidates_scr:
    ix, iy = scr2img(sx, sy)
    if 0 <= ix < w and 0 <= iy < h:
        best_cx, best_cy, best_r, valid = verify_bead(img, gray, hsv, ix, iy, search_r=45)
        print(f"  [{desc}]")
        print(f"    Screen: ({sx},{sy}) → Image: ({ix},{iy}) → Best: ({best_cx},{best_cy},r={best_r}) valid={valid}")
        # Show local pixel stats
        roi = gray[max(0,iy-20):min(h,iy+20), max(0,ix-20):min(w,ix+20)]
        roi_hsv = hsv[max(0,iy-20):min(h,iy+20), max(0,ix-20):min(w,ix+20)]
        if roi.size > 0:
            print(f"    Region: max={np.max(roi)} mean={np.mean(roi):.0f} sat_max={np.max(roi_hsv[:,:,1])}")
    else:
        print(f"  [{desc}] → OUT OF BOUNDS: ({ix},{iy})")

print("\nDone.")
