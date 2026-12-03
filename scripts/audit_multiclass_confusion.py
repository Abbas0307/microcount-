import os, glob, cv2, torch, numpy as np
from ultralytics import YOLO
from collections import Counter

val_images = sorted(glob.glob('data/real_with_hard_negatives/val/images/*.*'))
class_names = ['Fibre', 'Fragment', 'Film', 'Pellet'] # 0, 1, 2, 3

gt_dict = {}
total_gt_counts = Counter()
for img_p in val_images:
    lbl_p = img_p.replace('images', 'labels').rsplit('.', 1)[0] + '.txt'
    boxes = []
    if os.path.exists(lbl_p):
        img = cv2.imread(img_p)
        h, w = img.shape[:2]
        with open(lbl_p) as f:
            for l in f:
                c, x, y, bw, bh = map(float, l.split())
                cid = int(c)
                boxes.append((cid, (x-bw/2)*w, (y-bh/2)*h, (x+bw/2)*w, (y+bh/2)*h))
                total_gt_counts[cid] += 1
    gt_dict[img_p] = boxes

print("=== GROUND TRUTH CENSUS ON VALIDATION SPLIT (21 IMAGES) ===")
print(f"Total GT Particles: {sum(total_gt_counts.values())}")
for cid, cname in enumerate(class_names):
    print(f"  Class {cid} ({cname:8}): {total_gt_counts[cid]:2d} ({total_gt_counts[cid]/sum(total_gt_counts.values())*100:5.1f}%)")

models = {
    'Candidate v3 (Production)': 'models/microcount_yolo_real_v3_robust.pt',
    'Candidate P2 (YOLO11n-P2 GPU)': 'models/microcount_yolo11n_p2_gpu_trained.pt',
    'Model B (Hard Negative)': 'models/microcount_yolo_hard_negative.pt',
    'Model A (Synthetic Baseline)': 'models/microcount_yolo_trained.pt'
}

def compute_multiclass_metrics(model_path, conf=0.05, iou_thresh=0.25):
    m = YOLO(model_path)
    # confusion_matrix[true_class][pred_class], where 4 is Background (unmatched)
    # rows: true class (0..3, and 4 for false positive/background)
    # cols: pred class (0..3, and 4 for false negative/missed)
    cm = np.zeros((5, 5), dtype=int)
    
    total_preds_by_class = Counter()
    
    for img_p, gts in gt_dict.items():
        res = m.predict(img_p, conf=conf, imgsz=416, verbose=False)[0]
        preds = []
        for b in res.boxes:
            cid = int(b.cls[0])
            xyxy = b.xyxy[0].cpu().numpy()
            score = float(b.conf[0])
            preds.append((cid, xyxy[0], xyxy[1], xyxy[2], xyxy[3], score))
            total_preds_by_class[cid] += 1
            
        matched_gt = [False] * len(gts)
        matched_pred = [False] * len(preds)
        
        # Match each prediction to best IoU ground truth
        for p_idx, (pc, px1, py1, px2, py2, pconf) in enumerate(preds):
            best_iou = 0.0
            best_g_idx = -1
            for g_idx, (gc, gx1, gy1, gx2, gy2) in enumerate(gts):
                if matched_gt[g_idx]: continue
                ix1, iy1 = max(gx1, px1), max(gy1, py1)
                ix2, iy2 = min(gx2, px2), min(gy2, py2)
                iw, ih = max(0, ix2 - ix1), max(0, iy2 - iy1)
                inter = iw * ih
                union = (gx2-gx1)*(gy2-gy1) + (px2-px1)*(py2-py1) - inter
                iou = inter / (union + 1e-6)
                if iou > best_iou:
                    best_iou = iou
                    best_g_idx = g_idx
            if best_iou >= iou_thresh:
                matched_gt[best_g_idx] = True
                matched_pred[p_idx] = True
                true_c = gts[best_g_idx][0]
                cm[true_c, pc] += 1
            else:
                # Prediction did not match any GT -> False Positive (True = Background 4, Pred = pc)
                cm[4, pc] += 1
                
        # Unmatched ground truths -> False Negatives (True = gc, Pred = Background 4)
        for g_idx, (gc, gx1, gy1, gx2, gy2) in enumerate(gts):
            if not matched_gt[g_idx]:
                cm[gc, 4] += 1

    return cm, total_preds_by_class

for mname, mpath in models.items():
    print(f"\n=======================================================")
    print(f"EVALUATION: {mname} (conf >= 0.05)")
    print(f"=======================================================")
    cm, pred_counts = compute_multiclass_metrics(mpath, conf=0.05)
    
    print("\nCONFUSION MATRIX (Rows: Ground Truth, Cols: Prediction):")
    header = f"{'True \\ Pred':12} | " + " | ".join([f"{c:8}" for c in class_names]) + " | Missed (FN)"
    print(header)
    print("-" * len(header))
    for r in range(4):
        row_str = f"{class_names[r]:12} | "
        for c in range(4):
            row_str += f"{cm[r, c]:8d} | "
        row_str += f"{cm[r, 4]:11d}"
        print(row_str)
    # Background row (False Positives)
    bg_str = f"{'Background':12} | "
    for c in range(4):
        bg_str += f"{cm[4, c]:8d} | "
    bg_str += f"{'-':11}"
    print(bg_str)
    
    print("\nPER-CLASS PERFORMANCE BREAKDOWN:")
    per_class_f1 = []
    weights = []
    
    for c in range(4):
        tp = cm[c, c]
        # False positives for class c = predictions of class c that are NOT ground truth c
        # (either other classes misclassified as c, or background predicted as c)
        fp = sum(cm[r, c] for r in range(5) if r != c)
        # False negatives for class c = true instances of c that were not predicted as c
        fn = sum(cm[c, col] for col in range(5) if col != c)
        
        prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (2 * prec * rec) / (prec + rec) if (prec + rec) > 0 else 0.0
        
        gt_count = total_gt_counts[c]
        pred_count = pred_counts[c]
        weights.append(gt_count)
        per_class_f1.append(f1)
        
        print(f"  {class_names[c]:8} | GT: {gt_count:2d} | Pred: {pred_count:3d} | TP: {tp:2d} | FP: {fp:3d} | FN: {fn:2d} | Prec: {prec*100:5.1f}% | Rec: {rec*100:5.1f}% | F1: {f1:5.3f}")

    macro_f1 = np.mean(per_class_f1)
    weighted_f1 = np.average(per_class_f1, weights=weights) if sum(weights) > 0 else 0.0
    print(f"\n  MACRO F1-SCORE   : {macro_f1:5.3f}")
    print(f"  WEIGHTED F1-SCORE: {weighted_f1:5.3f}")
