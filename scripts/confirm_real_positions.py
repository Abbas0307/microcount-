import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# In user's screenshot:
# Notice that there are boxes around:
# 1) Large blue rectangle around the blue fibre: bbox=[225, 256, 1031, 518]
# 2) Teal rectangle around the film: bbox=[230, 362, 649, 753]
# 3) Green square around top sphere: bbox=[734, 92, 842, 200] (center 788, 146)
# 4) Orange box around TR shard: bbox=[1287, 70, 1416, 175]
# 5) Orange box around needle: bbox=[1074, 492, 1161, 612]
# 6) Orange box around mid shard: bbox=[1076, 347, 1116, 398]
# 7) Orange box around splinter: bbox=[800, 391, 859, 439]
# 8) Green square around blue bead: bbox=[184, 695, 272, 783] (center 228, 739)
# 9) Green square around lower-left sphere: bbox=[80, 941, 166, 1027] (center 123, 984)
# 10) Blue box around secondary fibre: bbox=[208, 894, 260, 967]
# 11) Green square around lower-right clear sphere: bbox=[1312, 820, 1418, 926] (center 1365, 873)
# 12) Green square around amber bead:
#     WAIT! Look at the amber bead in user's screenshot:
#     In user's screenshot, the amber bead is inside a green box! But what are its coordinates?
#     In user's screenshot, the amber bead is located around x=950, y=772!
#     Wait, where was cand_004 (Mid-Right Clear Pellet)?
#     The old code had cand_004 at cx=964, cy=831. But looking at roi_mid_right, the bead at cx=950, cy=772 IS THE AMBER/YELLOW BEAD!
#     Wait, the old code called it "Pellet (Clear Ball Lens - Right)" at (964, 831), but it's actually YELLOW/AMBER!
#     And the old code called (678, 757) "Pellet (Amber Spherical Bead)", which was a tiny pore!
#     And the old code had (417, 710) as "Pellet (Red Spherical Bead)", which was empty membrane at the film edge, completely missing the real red bead at (558, 792)!

# Let's verify every single visible particle on the sample:
# Let's crop:
# 1. Real Red Pellet: (558, 792), radius ~16
# 2. Mid-Left Clear Pellet 1: (118, 554), radius ~45
# 3. Far-Left Edge Clear Pellet 2: (11, 616), radius ~41 (partial sphere at border)
# 4. Small Translucent Bead / Fragment at far right (1430, 810)
# 5. Top-Right Angular Crystal Fragment
# 6. Secondary glass splinter next to needle (1140..1280, 520..630)

print("Coordinates verification script ready.")
