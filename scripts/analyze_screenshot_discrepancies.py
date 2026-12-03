import cv2
import numpy as np

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')

# In user's screenshot, what is boxed:
# 1. cand_001: Fibre arc (blue line) -> BOXED
# 2. cand_002: Film sheet (teal polygon) -> BOXED
# 3. Top clear sphere (788, 146) -> BOXED
# 4. Needle fragment (1110, 550) -> BOXED
# 5. Top-right crystal shard (1350, 120) -> BOXED
# 6. Blue bead (228, 739) -> BOXED
# 7. Lower-left clear sphere (123, 984) -> BOXED
# 8. Small blue stub (230, 930) cand_014 -> BOXED
# 9. Mid shard (1095, 370) -> BOXED
# 10. Mid-left splinter (830, 415) -> BOXED
# 11. Large clear sphere in lower-right at (1380, 870) -> BOXED
# 12. Amber bead: where is the box in user's screenshot?
# In user's screenshot: look at the amber bead at (950, 770): IT IS BOXED IN GREEN!
# Look at the box around (950, 770): there is a green box around the amber bead!
#
# BUT WHAT IS NOT BOXED IN USER'S SCREENSHOT?!
# Let's list every UNBOXED particle visible in user's screenshot:
# A) RED BEAD at (558, 792) -> COMPLETELY UNBOXED! (No box at all around the red dot!)
# B) MID-LEFT CLEAR SPHERE at (118, 554, r=45) -> COMPLETELY UNBOXED! (No box around it!)
# C) FAR-LEFT EDGE SPHERE at (11, 616, r=41) -> COMPLETELY UNBOXED! (No box around it!)
# D) UPPER-MID CLEAR PORE / ARTIFACT?
# E) Look at the triangular film sheet: there are two small squares inside/near the film edge:
#    - One near (420, 710) - wait, that's where the old code put the red bead! The old code had the red bead at (417, 710), which is INSIDE THE FILM / at the film edge! That was completely wrong!
#    - And the old code had amber bead at (678, 757), which is an empty pore between film and amber bead! That's why there's a box on empty pore at (678, 757) in user's screenshot, while the REAL RED BEAD at (558, 792) was MISSED!
# F) Look at the top-right above the lower-right clear sphere:
#    There is a small clear bead / pellet at (1430, 810) or small fragments in the right field!
# G) Look at the glass needle at (1110, 550): next to it is another faint translucent shard extending down-right!

print("Analysis of discrepancies complete.")
