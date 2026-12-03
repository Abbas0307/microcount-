import glob, os
from ultralytics import YOLO
from collections import Counter

models = {
    'Candidate v3': 'models/microcount_yolo_real_v3_robust.pt',
    'Candidate P2': 'models/microcount_yolo11n_p2_gpu_trained.pt',
    'Model B': 'models/microcount_yolo_hard_negative.pt',
    'Model A': 'models/microcount_yolo_trained.pt'
}

all_imgs = glob.glob('data/**/*.png', recursive=True) + glob.glob('data/**/*.jpg', recursive=True)
# filter out reports/runs
all_imgs = [img for img in all_imgs if 'reports' not in img and 'runs' not in img and 'scratch' not in img]

print(f"Total images to scan: {len(all_imgs)}")

for mname, mpath in models.items():
    m = YOLO(mpath)
    for img_p in all_imgs:
        res = m.predict(img_p, conf=0.05, imgsz=416, verbose=False)[0]
        n = len(res.boxes)
        if n == 17:
            classes = [int(b.cls[0]) for b in res.boxes]
            counts = Counter(classes)
            confs = [float(b.conf[0]) for b in res.boxes]
            print(f"MATCH 17 DETECTIONS: Model={mname} | Img={os.path.basename(img_p)} | Classes={counts} | Conf={min(confs)*100:.1f}%-{max(confs)*100:.1f}%")
