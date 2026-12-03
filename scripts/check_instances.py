import sys, os
sys.path.insert(0, os.path.abspath('.'))
import cv2
from backend.experimental_segmentation import ExperimentalInstanceSegmentationEngine

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')
instances, diag = ExperimentalInstanceSegmentationEngine.segment_and_analyze(img)
print(f"Total instances found: {len(instances)}")
for i, inst in enumerate(instances):
    name = inst.get("class_name")
    cid = inst.get("id")
    sc = inst.get("top_score", 0.0)
    status = inst.get("classification_status")
    box = inst.get("bbox")
    print(f"{i+1:2d}. {cid}: {name:12s} ({sc*100:4.1f}%) status={status} box={box}")
