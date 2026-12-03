import cv2
import numpy as np

img = cv2.imread('C:/Users/HP/Downloads/WhatsApp Image 2026-11-14 at 1.15.14 PM.jpeg')
crop = img[590:730, 160:300]
gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)

# Test candidate centers around (80..85, 68..74)
best_score = -1
best_center = (82, 72)
best_r = 48

for cx in range(75, 90):
    for cy in range(65, 78):
        for r in range(42, 52):
            # Compute radial gradient along perimeter of circle
            pts = [(int(cx + r * np.cos(t)), int(cy + r * np.sin(t))) for t in np.linspace(0, 2*np.pi, 36, endpoint=False)]
            # check brightness of rim (the silica rim is bright white)
            vals = [gray[y, x] for x, y in pts if 0 <= x < crop.shape[1] and 0 <= y < crop.shape[0]]
            if len(vals) == 36:
                score = np.mean(vals)
                if score > best_score:
                    best_score = score
                    best_center = (cx, cy)
                    best_r = r

print(f"Optimal Centric Diatom: local center={best_center}, radius={best_r}, global center=({160+best_center[0]}, {590+best_center[1]}), rim_brightness={best_score:.1f}")

# Draw optimal circle on crop and save
ann = crop.copy()
cv2.circle(ann, best_center, best_r, (0, 255, 0), 2)
cv2.imwrite('centric_diatom_optimal.png', ann)
print("Saved centric_diatom_optimal.png!")
