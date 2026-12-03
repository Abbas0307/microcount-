import cv2
import numpy as np

img = cv2.imread('zoom_ciliate_region.png')
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

for th_val in [85, 95, 105, 115]:
    _, th = cv2.threshold(gray, th_val, 255, cv2.THRESH_BINARY)
    cnts, _ = cv2.findContours(th, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    print(f"--- Threshold {th_val} ---")
    for c in cnts:
        a = cv2.contourArea(c)
        if a > 800:
            bx, by, bw, bh = cv2.boundingRect(c)
            rect = cv2.minAreaRect(c)
            print(f"  Contour area={a:.0f}, global box=({800+bx}, {450+by}, {bw}, {bh}), rect_center=({800+rect[0][0]:.1f}, {450+rect[0][1]:.1f}), size=({rect[1][0]:.1f}, {rect[1][1]:.1f}), angle={rect[2]:.1f}")
