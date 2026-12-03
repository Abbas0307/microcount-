import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')
b = img[:, :, 0].astype(int)
g = img[:, :, 1].astype(int)
r = img[:, :, 2].astype(int)
blue_mask = ((b - np.maximum(g, r) > 28) & (b > 80)).astype(np.uint8) * 255

num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(blue_mask)
sorted_idx = np.argsort(stats[:, cv2.CC_STAT_AREA])[::-1]
f_mask = (labels == sorted_idx[1]).astype(np.uint8) * 255

# Morphological skeletonization
skel = np.zeros(f_mask.shape, np.uint8)
element = cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3))
temp = f_mask.copy()

while True:
    eroded = cv2.erode(temp, element)
    opened = cv2.morphologyEx(eroded, cv2.MORPH_OPEN, element)
    subset = cv2.subtract(eroded, opened)
    skel = cv2.bitwise_or(skel, subset)
    temp = eroded.copy()
    if cv2.countNonZero(temp) == 0:
        break

print(f"Raw Morphological Skeleton pixels: {cv2.countNonZero(skel)}")

# Euclidean distance transform to find local cross-sectional thickness
dist = cv2.distanceTransform(f_mask, cv2.DIST_L2, 5)
skel_dist = dist[skel > 0]
mean_radius = np.mean(skel_dist)
mean_thickness = 2.0 * mean_radius
print(f"Mean distance radius along skeleton: {mean_radius:.2f} px")
print(f"True mean thickness: {mean_thickness:.2f} px")

# Find the true continuous arc centerline
# The filament starts at (x ~ 225, y ~ 518) and terminates around (x ~ 1031, y ~ 430)
# Let's find connected components in the skeleton or trace the longest path
num_s_labels, s_labels, s_stats, _ = cv2.connectedComponentsWithStats(skel)
print(f"Skeleton branches/connected components: {num_s_labels}")
main_s_idx = np.argsort(s_stats[:, cv2.CC_STAT_AREA])[::-1][1]
main_skel = (s_labels == main_s_idx).astype(np.uint8)
main_skel_pixels = cv2.countNonZero(main_skel)
print(f"Main skeleton component pixel length: {main_skel_pixels} px")

# Check bounding box of the fibre
y_indices, x_indices = np.where(f_mask > 0)
x_min, x_max = int(np.min(x_indices)), int(np.max(x_indices))
y_min, y_max = int(np.min(y_indices)), int(np.max(y_indices))
print(f"Fibre bounding box: x=[{x_min}, {x_max}], y=[{y_min}, {y_max}], span=({x_max-x_min} x {y_max-y_min})")

# Let's trace the ordered centerline polyline from left endpoint to right endpoint
# using a graph / distance march along the main skeleton
leftmost_pt = (x_indices[np.argmin(x_indices)], y_indices[np.argmin(x_indices)])
rightmost_pt = (x_indices[np.argmax(x_indices)], y_indices[np.argmax(x_indices)])
print(f"Leftmost visible filament point: {leftmost_pt}")
print(f"Rightmost visible filament point: {rightmost_pt}")

# Geodesic arc length estimation:
# In an 8-connected grid, arc length = N_direct + sqrt(2) * N_diagonal
# Or polyline length of sampled centerline:
points = np.column_stack((x_indices[skel[y_indices, x_indices] > 0], y_indices[skel[y_indices, x_indices] > 0]))
# Sort points by x coordinate roughly along the arc
sorted_pts = points[np.argsort(points[:, 0])]
# Downsample to 100 smooth points along the arc
sampled_indices = np.linspace(0, len(sorted_pts) - 1, 80, dtype=int)
sampled_curve = sorted_pts[sampled_indices]

# Compute true polyline length along the curve
seg_lengths = np.sqrt(np.sum(np.diff(sampled_curve, axis=0)**2, axis=1))
total_arc_length = np.sum(seg_lengths)
print(f"True Arc/Centerline Length along the filament: {total_arc_length:.1f} px")
print(f"True Physical Aspect Ratio (Arc / Mean Thickness): {total_arc_length / mean_thickness:.2f}")
