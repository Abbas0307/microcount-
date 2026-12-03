import os, glob, cv2, torch, numpy as np
from ultralytics import YOLO

val_images = glob.glob('data/real_with_hard_negatives/val/images/*.*')
gt_dict = {}
for img_p in val_images:
    lbl_p = img_p.replace('images', 'labels').rsplit('.', 1)[0] + '.txt'
    boxes = []
    if os.path.exists(lbl_p):
        img = cv2.imread(img_p)
        h, w = img.shape[:2]
        with open(lbl_p) as f:
            for l in f:
                c, x, y, bw, bh = map(float, l.split())
                boxes.append((int(c), (x-bw/2)*w, (y-bh/2)*h, (x+bw/2)*w, (y+bh/2)*h))
    gt_dict[img_p] = boxes

def eval_m(model_path, confs):
    m = YOLO(model_path)
    res_table = {}
    for conf in confs:
        tp, fp, fn = 0, 0, 0
        blank_fp = 0
        abs_errs = []
        for img_p, gts in gt_dict.items():
            res = m.predict(img_p, conf=conf, imgsz=416, verbose=False)[0]
            preds = res.boxes.xyxy.cpu().numpy()
            n_gt = len(gts)
            n_pr = len(preds)
            abs_errs.append(abs(n_pr - n_gt))
            if n_gt == 0 and n_pr > 0:
                blank_fp += n_pr
            
            matched = [False]*len(preds)
            for gc, gx1, gy1, gx2, gy2 in gts:
                best_iou = 0.0
                best_idx = -1
                for i, (px1, py1, px2, py2) in enumerate(preds):
                    if matched[i]: continue
                    ix1, iy1 = max(gx1, px1), max(gy1, py1)
                    ix2, iy2 = min(gx2, px2), min(gy2, py2)
                    iw, ih = max(0, ix2 - ix1), max(0, iy2 - iy1)
                    inter = iw * ih
                    union = (gx2-gx1)*(gy2-gy1) + (px2-px1)*(py2-py1) - inter
                    iou = inter / (union + 1e-6)
                    if iou > best_iou:
                        best_iou = iou
                        best_idx = i
                if best_iou >= 0.25:
                    tp += 1
                    matched[best_idx] = True
                else:
                    fn += 1
            fp += sum(1 for match in matched if not match)
        prec = tp / (tp + fp) if (tp + fp) > 0 else 0
        rec = tp / (tp + fn) if (tp + fn) > 0 else 0
        f1 = 2 * prec * rec / (prec + rec) if (prec + rec) > 0 else 0
        mae = np.mean(abs_errs)
        res_table[conf] = {'tp': tp, 'fp': fp, 'fn': fn, 'prec': prec, 'rec': rec, 'f1': f1, 'mae': mae, 'blank_fp': blank_fp}
    return res_table

models = {
    'Candidate v3 (Production)': 'models/microcount_yolo_real_v3_robust.pt',
    'Candidate P2 (YOLO11n-P2 GPU)': 'models/microcount_yolo11n_p2_gpu_trained.pt',
    'Model B (Hard Negative)': 'models/microcount_yolo_hard_negative.pt',
    'Model A (Synthetic Baseline)': 'models/microcount_yolo_trained.pt'
}
confs = [0.25, 0.10, 0.05, 0.01]
for name, p in models.items():
    print(f'=== {name} ===')
    r = eval_m(p, confs)
    for c in confs:
        d = r[c]
        print(f"Conf {c:4.2f} | TP: {d['tp']:2d} | FP: {d['fp']:3d} | FN: {d['fn']:2d} | Prec: {d['prec']*100:5.1f}% | Rec: {d['rec']*100:5.1f}% | F1: {d['f1']:5.3f} | MAE: {d['mae']:5.2f} | Blank FP: {d['blank_fp']:3d}")
