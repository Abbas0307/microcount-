import cv2

img = cv2.imread('C:/Users/HP/Downloads/WhatsApp Image 2026-11-14 at 1.15.14 PM.jpeg')
# Zoom in on X: 800..1150, Y: 450..750
zoom = img[450:750, 800:1150]
cv2.imwrite('zoom_ciliate_region.png', zoom)

# Let's also zoom in on:
# 1. The blue fibre on the left (X: 180..400, Y: 220..550)
cv2.imwrite('zoom_fibre_left.png', img[220:550, 180:400])

# 2. The centric diatom (X: 180..320, Y: 600..750)
cv2.imwrite('zoom_centric_diatom.png', img[600:750, 180:320])

print("Saved zoomed regions!")
