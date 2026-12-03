"""
MicroCount AI — End-to-End Evaluation of Two-Stage Architecture
Chains Candidate v3 Proposal Generator (Stage 1) + PyTorch Balanced Classifier (Stage 2)
Evaluates on the 21-image validation split (68 ground truth particles).
"""

import os
import sys
import glob
import cv2
import numpy as np
import torch
from collections import Counter
sys.path.insert(0, os.path.abspath('.'))
from ultralytics import YOLO
from scripts.test_extract_scores_function import extract_yolo_predictions_with_scores
from scripts.two_stage_pytorch_classifier import MorphologyMLP, extract_patch_features

class_names = {0: 'Fibre', 1: 'Fragment', 2: 'Film', 3: 'Pellet'}

def compute_iou(boxA, boxB):
    xA = max(boxA[0], boxB[0])
    yA = max(boxA[1], boxB[1])
    xB = min(boxA[2], boxB[2])
    yB = min(boxA[3], boxB[3])
    inter = max(0.0, xB - xA) * max(0.0, yB - yA)
    areaA = max(1e-6, (boxA[2] - boxA[0]) * (boxA[3] - boxA[1]))
    areaB = max(1e-6, (boxB[2] - boxB[0]) * (boxB[3] - boxB[1]))
    return inter / float(areaA + areaB - inter)

def load_ground_truth(val_dir):
    lbl_dir = os.path.join(val_dir, 'labels')
    img_dir = os.path.join(val_dir, 'images')
    images = sorted(glob.glob(os.path.join(img_dir, '*.png')))
    
    gt_by_img = {}
    for img_p in images:
        stem = os.path.splitext(os.path.basename(img_p))[0]
        lbl_p = os.path.join(lbl_dir, stem + '.txt')
        boxes = []
        if os.path.exists(lbl_p):
            with open(lbl_p) as fp:
                for line in fp:
                    parts = line.strip().split()
                    if not parts: continue
                    cid = int(parts[0])
                    cx, cy, w, h = float(parts[1]), float(parts[2]), float(parts[3]), float(parts[4])
                    # Convert to [x1, y1, x2, y2] in 416 px
                    x1 = (cx - w / 2.0) * 416.0
                    y1 = (cy - h / 2.0) * 416.0
                    x2 = (cx + w / 2.0) * 416.0
                    y2 = (cy + h / 2.0) * 416.0
                    boxes.append({'class_id': cid, 'bbox': [x1, y1, x2, y2]})
        gt_by_img[img_p] = boxes
    return gt_by_img

if __name__ == '__main__':
    # 1. Load Stage 1 Detector (Candidate v3)
    detector = YOLO('models/microcount_yolo_real_v3_robust.pt')
    
    # 2. Load Stage 2 Classifier
    ckpt = torch.load('models/microcount_morphology_stage2_classifier.pt', weights_only=False)
    clf = MorphologyMLP(in_features=10, num_classes=4)
    clf.load_state_dict(ckpt['model_state_dict'])
    clf.eval()
    feat_mean = ckpt['feature_mean']
    feat_std = ckpt['feature_std']
    
    val_dir = 'data/real_with_hard_negatives/val'
    gt_data = load_ground_truth(val_dir)
    print(f"Loaded validation set: {len(gt_data)} images")
    
    # Confusion matrix: 5x5 (Classes 0..3 + Background)
    cm = np.zeros((5, 5), dtype=int)
    
    total_proposals = 0
    classified_proposals = {0: 0, 1: 0, 2: 0, 3: 0}
    
    for img_p, gt_boxes in gt_data.items():
        img = cv2.imread(img_p)
        h, w = img.shape[:2]
        
        # Stage 1: Get Candidate Proposals at operating threshold conf >= 0.05
        raw_dets = extract_yolo_predictions_with_scores(detector, img, conf_thresh=0.05)
        raw_dets = [d for d in raw_dets if d['confidence'] >= 0.05]
        total_proposals += len(raw_dets)
        
        matched_gt = set()
        
        for det in raw_dets:
            bx1, by1, bx2, by2 = det['bbox']
            # Convert to normalized for feature extractor
            cx_n = ((bx1 + bx2) / 2.0) / w
            cy_n = ((by1 + by2) / 2.0) / h
            w_n = (bx2 - bx1) / w
            h_n = (by2 - by1) / h
            
            feats = extract_patch_features(img, [cx_n, cy_n, w_n, h_n])
            if feats is not None:
                feats_norm = (np.array(feats, dtype=np.float32) - feat_mean) / feat_std
                with torch.no_grad():
                    logits = clf(torch.from_numpy(feats_norm).unsqueeze(0))
                    probs = torch.softmax(logits, dim=1).numpy()[0]
                    pred_cid = int(np.argmax(probs))
            else:
                pred_cid = det['class_id']
                
            classified_proposals[pred_cid] += 1
            
            # Match against GT
            best_iou = 0.0
            best_gt_idx = -1
            for g_idx, g in enumerate(gt_boxes):
                if g_idx in matched_gt: continue
                iou = compute_iou([bx1, by1, bx2, by2], g['bbox'])
                if iou > best_iou:
                    best_iou = iou
                    best_gt_idx = g_idx
                    
            if best_iou >= 0.40:
                matched_gt.add(best_gt_idx)
                gt_cid = gt_boxes[best_gt_idx]['class_id']
                cm[gt_cid, pred_cid] += 1
            else:
                # Background False Positive
                cm[4, pred_cid] += 1
                
        # Count unmatched GT as FN
        for g_idx, g in enumerate(gt_boxes):
            if g_idx not in matched_gt:
                cm[g['class_id'], 4] += 1
                
    print("\n=== TWO-STAGE PIPELINE 5x5 CONFUSION MATRIX (VAL SPLIT) ===")
    print("GT \\ Pred      Fibre  Fragment  Film  Pellet  Background(FN)")
    labels = ['Fibre', 'Fragment', 'Film', 'Pellet', 'Background(FP)']
    for r in range(5):
        print(f"{labels[r]:14} {cm[r,0]:5}  {cm[r,1]:8}  {cm[r,2]:4}  {cm[r,3]:6}  {cm[r,4]:14}")
        
    print("\n=== PER-CLASS END-TO-END METRICS ON VALIDATION ===")
    precisions, recalls, f1s = [], [], []
    for c in range(4):
        tp = cm[c, c]
        fp = cm[:, c].sum() - tp
        fn = cm[c, :].sum() - tp
        prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (2 * prec * rec) / (prec + rec) if (prec + rec) > 0 else 0.0
        precisions.append(prec)
        recalls.append(rec)
        f1s.append(f1)
        gt_tot = cm[c, :].sum()
        print(f"{labels[c]:10} (GT={gt_tot:2}): Prec={prec*100:5.1f}%, Rec={rec*100:5.1f}%, F1={f1:.4f}")
        
    macro_f1 = np.mean([f for i, f in enumerate(f1s) if cm[i, :4].sum() + cm[i, 4] > 0])
    gt_total = cm[:4, :].sum()
    weighted_f1 = sum(f * cm[i, :].sum() for i, f in enumerate(f1s)) / gt_total
    print(f"\nEnd-to-End Macro F1:    {macro_f1:.4f}")
    print(f"End-to-End Weighted F1: {weighted_f1:.4f}")
    print(f"Total Proposals: {total_proposals} -> Fibre={classified_proposals[0]}, Frag={classified_proposals[1]}, Film={classified_proposals[2]}, Pellet={classified_proposals[3]}")
