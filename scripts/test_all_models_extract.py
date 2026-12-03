import cv2, os, sys
from ultralytics import YOLO

sys.path.insert(0, os.path.abspath('.'))
from scripts.test_extract_scores_function import extract_yolo_predictions_with_scores

models = [
    ('Candidate v3', 'models/microcount_yolo_real_v3_robust.pt'),
    ('Candidate P2', 'models/microcount_yolo11n_p2_gpu_trained.pt'),
    ('Model B', 'models/microcount_yolo_hard_negative.pt')
]

img = cv2.imread('data/real/split/train/images/REAL_PS_SDS_0.01mM_PS_3.1_10_7_21.png')

for m_id, path in models:
    m = YOLO(path)
    dets = extract_yolo_predictions_with_scores(m, img, conf_thresh=0.05)
    print(f"{m_id:15} -> {len(dets)} detections extracted with scores!")
    if dets:
        d0 = dets[0]
        print(f"   D0: {d0['class_name']} ({d0['confidence']*100:.1f}%) | Scores: {d0['class_scores']}")
