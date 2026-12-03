import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# 1. Top-Right Shard:
poly_tr_shard = [
    [1295, 68], [1382, 100], [1418, 145], [1405, 175],
    [1370, 178], [1310, 150], [1286, 100]
]

# 2. Parallel splinter:
# In test_shards_overlay.png, it's slightly too low and to the right.
# Let's align it directly over the visible filament next to the white needle:
# White needle is at [[1074, 500], [1125, 599], [1156, 612], [1150, 599], [1161, 592], [1139, 587], [1093, 518], [1107, 505], [1088, 492]]
# The splinter extends from apex (1102, 460) to (1230, 570):
poly_splinter = [
    [1115, 475], [1240, 580], [1230, 592], [1105, 485]
]

# 3. Bottom-Right Shard:
poly_lr_shard = [
    [1320, 892], [1338, 935], [1342, 980], [1320, 1060],
    [1274, 1042], [1228, 1018], [1264, 965]
]

vis = img.copy()
cv2.polylines(vis, [np.array(poly_splinter)], True, (0, 165, 255), 2)
cv2.imwrite('data/real_user_uploads/test_splinter2.png', vis)
print("Saved test_splinter2.png")
