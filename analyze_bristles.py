import cv2
import numpy as np

img = cv2.imread('C:/Users/HP/Downloads/WhatsApp Image 2026-11-14 at 1.15.14 PM.jpeg')

# Look at the screenshot media_1794828917970_e6866955.jpg:
# In the screenshot:
# There is an oval green mask in the middle of the field:
# Look at where it was placed:
# Center was around (962.4, 572.2).
# BUT LOOK AT WHAT IS UNDER AND TO THE RIGHT OF IT:
# The organism actually has:
# 1. An elliptical body with ribs (transverse striae) ~ (X: 900..1020, Y: 530..680)?
# Wait, let's look at the white hairs/bristles:
# Where do the white hairs/bristles start and end?
# Let's inspect pixel brightness along the bristles:

crop = img[450:750, 750:1150]
gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)

# The white bristles/cilia are very bright (intensity > 110)
# Let's print the bounding box of all pixels that belong to this organism:
# Between X: 850..1100, Y: 500..750:
roi = gray[50:270, 100:350] # corresponds to Y: 500..720, X: 850..1100
# The background membrane is around 60-80 intensity
# Bristles and cell wall are bright
bristles = (roi > 105).astype(np.uint8) * 255
cnts, _ = cv2.findContours(bristles, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
large_cnts = [c for c in cnts if cv2.contourArea(c) > 20]
print(f"Number of bright components: {len(large_cnts)}")
if large_cnts:
    all_pts = np.vstack(large_cnts)
    bx, by, bw, bh = cv2.boundingRect(all_pts)
    hull = cv2.convexHull(all_pts)
    print(f"Bounding box of all bright structures: local=({bx}, {by}, {bw}, {bh}), global=({850+bx}, {500+by}, {bw}, {bh})")

    # Fit a minAreaRect to the hull
    rect = cv2.minAreaRect(hull)
    print(f"MinAreaRect of organism + cilia: center=({850+rect[0][0]:.1f}, {500+rect[0][1]:.1f}), size={rect[1]}, angle={rect[2]}")

# Let's also check the actual cell body vs cilia
# Save threshold visualization
cv2.imwrite('ciliate_roi_bristles.png', bristles)
