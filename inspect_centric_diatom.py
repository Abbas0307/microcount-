import cv2
import numpy as np

img = cv2.imread('C:/Users/HP/Downloads/WhatsApp Image 2026-11-14 at 1.15.14 PM.jpeg')
# In region X: 160..320, Y: 580..750:
crop = img[580:750, 160:320]
gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)

# The centric diatom is a circular silica wheel with radiating spokes/punctae
# In the screenshot media_1794828917970_e6866955.jpg:
# There is a green circle labeled as Pellet at (186, 697) or something,
# AND another green polygon!
# Let's see: what are the candidates in that region currently in backend/experimental_segmentation.py?
from backend.experimental_segmentation import ExperimentalInstanceSegmentationEngine
particles, _ = ExperimentalInstanceSegmentationEngine.segment_and_analyze(img)
print("Candidates in centric diatom region:")
for p in particles:
    bx1, by1, bx2, by2 = p['bbox']
    if 100 < bx1 < 320 and 550 < by1 < 750:
        print(f"  {p['id']}: class={p['class_name']} subtype={p.get('organism_subtype')} bbox={p['bbox']}")
