import cv2
import numpy as np

img = cv2.imread('zoom_ciliate_region.png') # shape: (300, 350, 3) = Y: 450..750, X: 800..1150
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# Find all prominent objects in this region:
# 1. Look around local X: 30..150, Y: 80..220 -> (global X: 830..950, Y: 530..670)
# 2. Look around local X: 150..300, Y: 90..260 -> (global X: 950..1100, Y: 540..710)
# Let's print the mean intensity, standard deviation, and bounding boxes:

# Object 1 (Green mask in screenshot was around global X: 913..1050, Y: 484..660)
# But wait! Look at the screenshot media_1794828917970_e6866955.jpg:
# In the screenshot, look at the green mask:
# The green mask has ribs/striae inside it!
# AND to the bottom-right of it, sticking out from underneath, is a long hairy tail/ciliated body!
# In other words:
# THE CILIATED ORGANISM EXTENDS MUCH FURTHER DOWN AND RIGHT!
# Or is it an elongated ciliate whose full body extends from (X: 880, Y: 520) all the way to (X: 1080, Y: 700)?
# Let's measure the exact orientation of the ciliate:
# Its long axis goes from upper-left (near 880, 520) to lower-right (near 1060, 680)!
# Angle is ~ +40 degrees (or -50 degrees), NOT 135 degrees!
# Let's check!

ret, th = cv2.threshold(gray, 70, 255, cv2.THRESH_BINARY)
cnts, _ = cv2.findContours(th, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
for i, c in enumerate(cnts):
    a = cv2.contourArea(c)
    if a > 1000:
        rect = cv2.minAreaRect(c)
        bx, by, bw, bh = cv2.boundingRect(c)
        print(f"Large contour {i}: area={a}, local box=({bx}, {by}, {bw}, {bh}), global box=({800+bx}, {450+by}, {bw}, {bh}), minAreaRect={rect}")
