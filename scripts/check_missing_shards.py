import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# In user's screenshot:
# Around (1300..1440, 50..200):
# Top-right angular shard is at [1287, 70, 1416, 175].
# But let's check:
# 1. Look right below the top-right shard:
# Is there another shard?
# In full_image_grid: at x=1090, y=370 there is cand_010.
# At x=830, y=415 there is cand_013.
# At x=1110, y=550 there is needle cand_012.
# Next to the needle at x=1150..1250, y=520..630: there is a long diagonal faint glass splinter!
# Let's crop that region!
roi_splinter = img[500:650, 1140:1280]
cv2.imwrite('data/real_user_uploads/splinter_crop.png', roi_splinter)

# Also look below lower-right clear sphere (x=1200..1350, y=850..1050):
# In full_image_grid at x=1220..1300, y=900..1050: there is a large crystalline shard at the bottom right!
# Look at full_image_grid around x=1250, y=950:
roi_lr_shard = img[880:1060, 1220:1350]
cv2.imwrite('data/real_user_uploads/lr_shard_crop.png', roi_lr_shard)

# Also at the very bottom right corner (x=1300..1448, y=950..1086):
roi_br_corner = img[920:1086, 1300:1448]
cv2.imwrite('data/real_user_uploads/br_corner_crop.png', roi_br_corner)

print("Saved candidate shard crops.")
