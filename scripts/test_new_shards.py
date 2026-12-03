import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# 1. Glass Needle 2 (parallel splinter):
# In splinter_crop.png (origin y=500, x=1140):
# Slanted glass filament right next to the white needle:
# Top apex: x ≈ 1146, y ≈ 514
# Right edge: x ≈ 1276, y ≈ 628
# Bottom edge: x ≈ 1262, y ≈ 636
# Left edge: x ≈ 1138, y ≈ 522
poly_splinter = [[1146, 514], [1276, 628], [1264, 636], [1138, 524]]

# 2. Large Bottom-Right Shard:
# In lr_shard_crop.png (origin y=880, x=1220):
# Apex / top: x ≈ 1320, y ≈ 892
# Upper-right notch: x ≈ 1338, y ≈ 935
# Mid-right edge: x ≈ 1342, y ≈ 980
# Bottom-right corner: x ≈ 1320, y ≈ 1060
# Bottom center notch: x ≈ 1274, y ≈ 1042
# Lower-left corner: x ≈ 1228, y ≈ 1018
# Mid-left edge: x ≈ 1264, y ≈ 965
poly_lr_shard = [
    [1320, 892], [1338, 935], [1342, 980], [1320, 1060],
    [1274, 1042], [1228, 1018], [1264, 965]
]

# 3. Top-Right Shard (cand_008):
# Let's get the exact convex/snug polygon for cand_008:
# In crop_cand_008_fragment:
# The shard is located at x ≈ 1285..1420, y ≈ 65..180:
# [1295, 68], [1382, 100], [1418, 145], [1405, 175], [1370, 178], [1310, 150], [1286, 100]
poly_tr_shard = [
    [1295, 68], [1382, 100], [1418, 145], [1405, 175],
    [1370, 178], [1310, 150], [1286, 100]
]

# Let's test all these on the full image!
vis = img.copy()
cv2.polylines(vis, [np.array(poly_splinter)], True, (0, 165, 255), 2)
cv2.polylines(vis, [np.array(poly_lr_shard)], True, (0, 165, 255), 2)
cv2.polylines(vis, [np.array(poly_tr_shard)], True, (0, 165, 255), 2)

cv2.imwrite('data/real_user_uploads/test_shards_overlay.png', vis)
print("Saved test_shards_overlay.png")
