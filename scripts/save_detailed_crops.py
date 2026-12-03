import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# Let's inspect candidate regions with high-resolution crops
crops = {
    "bead_far_left_mid": (0, 500, 100, 620),     # (x=68, y=560) and (x=15, y=600)
    "bead_red": (390, 690, 445, 745),            # red bead (417, 710)
    "bead_bottom_mid": (640, 735, 700, 790),     # amber bead
    "shard_needle": (1070, 480, 1180, 630),      # needle fragment
    "shard_mid": (1060, 330, 1130, 410),         # mid shard
    "shard_top_right": (1270, 50, 1430, 190),    # top right glass shard
    "shard_bottom_right": (1280, 830, 1440, 1030),# bottom right needle / shard below LR clear sphere
    "tiny_beads_far_right": (1380, 500, 1448, 620),
}

for name, (x1, y1, x2, y2) in crops.items():
    c = img[y1:y2, x1:x2].copy()
    cv2.imwrite(f'data/real_user_uploads/crop_{name}.png', c)
    print(f"Saved crop_{name}.png")
