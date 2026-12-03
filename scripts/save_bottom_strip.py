import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# In full_image_grid: Look at y=700..850, x=300..1000
# Let's save a strip:
strip = img[700:850, 300:1000].copy()
for x in range(0, 700, 50):
    cv2.line(strip, (x, 0), (x, 150), (255, 0, 0), 1)
    cv2.putText(strip, str(x + 300), (x + 2, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 0, 0), 1)
for y in range(0, 150, 50):
    cv2.line(strip, (0, y), (700, y), (255, 0, 0), 1)
    cv2.putText(strip, str(y + 700), (5, y + 15), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 0, 0), 1)

cv2.imwrite('data/real_user_uploads/bottom_strip.png', strip)
print("Saved bottom_strip.png")
