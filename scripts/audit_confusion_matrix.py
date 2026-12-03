import cv2, os, glob
import numpy as np
from ultralytics import YOLO

def compute_iou(boxA, boxB):
    xA = max(boxA[0], boxB[0])
    yA = max(boxA[1], boxB[1])
    xB = min(boxA[2], boxB[2])
    yB = min(boxA[3], boxB[3])
    inter = max(0.0, xB - xA) * max(0.0, yB - yA)
    areaA = (boxA[2] - boxA[0]) * (boxA[3] - boxA[1])
    areaB = (boxB[2] - boxB[0]) * (boxB[3] - boxB[1])
    return inter / max(1e-6, areaA + areaB - inter)

val_dir = 'data/real_with_hard_negatives/val/images'
val_imgs = sorted(glob.glob(os.path.join(val_dir, '*.*')))

models = {
    'Candidate v3 (Production)': 'models/microcount_yolo_real_v3_robust.pt',
    'Candidate P2 (P2-GPU)': 'models/microcount_yolo11n_p2_gpu_trained.pt',
    'Model B (Hard-Negative)': 'models/microcount_yolo_hard_negative.pt'
}

classes = ['Fibre', 'Fragment', 'Film', 'Pellet']

for m_name, m_path in models.items():
    model = YOLO(m_path)
    conf_mat = np.zeros((4, 4), dtype=int)
    unmatched_gt = np.zeros(4, dtype=int)
    unmatched_pred = np.zeros(4, dtype=int)

    for img_p in val_imgs:
        im = cv2.imread(img_p)
        h, w = im.shape[:2]
        lbl_p = img_p.replace('images', 'labels').rsplit('.', 1)[0] + '.txt'
        gt_boxes = []
        if os.path.exists(lbl_p):
            with open(lbl_p) as f:
                for l in f:
                    if l.strip():
                        parts = l.strip().split()
                        c, cx, cy, bw, bh = int(parts[0]), float(parts[1])*w, float(parts[2])*h, float(parts[3])*w, float(parts[4])*h
                        gt_boxes.append([cx - bw/2, cy - bh/2, cx + bw/2, cy + bh/2, c])
        
        res = model.predict(im, conf=0.05, imgsz=416, iou=0.40, agnostic_nms=True, verbose=False)[0]
        pred_boxes = []
        for b in res.boxes:
            xy = b.xyxy[0].tolist()
            pred_boxes.append([xy[0], xy[1], xy[2], xy[3], int(b.cls[0]), float(b.conf[0])])
        
        matched_gt = set()
        matched_pred = set()
        for p_idx, pb in enumerate(pred_boxes):
            best_iou = 0
            best_gt_idx = -1
            for g_idx, gb in enumerate(gt_boxes):
                if g_idx in matched_gt: continue
                iou = compute_iou(pb[:4], gb[:4])
                if iou > best_iou:
                    best_iou = iou
                    best_gt_idx = g_idx
            if best_iou >= 0.25:
                matched_gt.add(best_gt_idx)
                matched_pred.add(p_idx)
                gt_c = gt_boxes[best_gt_idx][4]
                pr_c = pb[4]
                conf_mat[gt_c, pr_c] += 1
                
        for g_idx, gb in enumerate(gt_boxes):
            if g_idx not in matched_gt:
                unmatched_gt[gb[4]] += 1
        for p_idx, pb in enumerate(pred_boxes):
            if p_idx not in matched_pred:
                unmatched_pred[pb[4]] += 1

    print(f"\n=== CONFUSION MATRIX: {m_name} (Conf=0.05, imgsz=416) ===")
    print(f"{'GT \\\\ Pred':12s} | {'Fibre':8s} | {'Fragment':8s} | {'Film':8s} | {'Pellet':8s} | {'Missed FN':10s}")
    for r in range(4):
        print(f"{classes[r]:12s} | {conf_mat[r,0]:8d} | {conf_mat[r,1]:8d} | {conf_mat[r,2]:8d} | {conf_mat[r,3]:8d} | {unmatched_gt[r]:10d}")

    print("Unmatched False Positives (Hallucinations):")
    for c in range(4):
        print(f"  Predicted {classes[c]:10s}: {unmatched_pred[c]} false alarms")
