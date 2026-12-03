"""
MicroCount AI — Comprehensive Locked Independent Test Set Evaluation
Evaluates all models on the 14 locked test images (655 ground truth particles).
STRICT READ-ONLY INTEGRITY:
- Test annotations and images are never modified.
- Evaluation runs across all 4 frozen checkpoints + new experimental models.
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
from scripts.evaluate_two_stage_pipeline import load_ground_truth, compute_iou

test_dir = 'data/real_with_hard_negatives/test'
gt_data = load_ground_truth(test_dir)
print(f"Loaded {len(gt_data)} locked test images.")

# Count GT classes
gt_counts = Counter()
for b_list in gt_data.values():
    for b in b_list:
        gt_counts[b['class_id']] += 1
class_names = {0: 'Fibre', 1: 'Fragment', 2: 'Film', 3: 'Pellet'}
print("Locked Test Ground Truth Composition:")
for c in range(4):
    print(f"  {class_names[c]:8}: {gt_counts[c]} particles")

models = [
    ('Candidate v3 (Prod Ref)', 'models/microcount_yolo_real_v3_robust.pt'),
    ('Candidate P2 (P2 GPU)', 'models/microcount_yolo11n_p2_gpu_trained.pt'),
    ('Model B (Hard Negative)', 'models/microcount_yolo_hard_negative.pt'),
    ('Model A (Synthetic Proxy)', 'models/microcount_yolo_trained.pt'),
    ('Exp Balanced YOLO (New)', 'models/microcount_yolo_exp_balanced.pt')
]

for m_name, m_path in models:
    if not os.path.exists(m_path): continue
    m = YOLO(m_path)
    cm = np.zeros((5, 5), dtype=int)
    total_preds = 0
    by_cls = Counter()
    image_counts = []
    
    for img_p, gt_boxes in gt_data.items():
        img = cv2.imread(img_p)
        dets = extract_yolo_predictions_with_scores(m, img, conf_thresh=0.05)
        dets = [d for d in dets if d['confidence'] >= 0.05]
        total_preds += len(dets)
        image_counts.append((len(gt_boxes), len(dets)))
        
        matched_gt = set()
        for d in dets:
            cid = d['class_id']
            by_cls[cid] += 1
            bbox = d['bbox']
            best_iou, best_idx = 0.0, -1
            for g_idx, g in enumerate(gt_boxes):
                if g_idx in matched_gt: continue
                iou = compute_iou(bbox, g['bbox'])
                if iou > best_iou: best_iou, best_idx = iou, g_idx
            if best_iou >= 0.40:
                matched_gt.add(best_idx)
                cm[gt_boxes[best_idx]['class_id'], cid] += 1
            else:
                cm[4, cid] += 1
        for g_idx, g in enumerate(gt_boxes):
            if g_idx not in matched_gt: cm[g['class_id'], 4] += 1
            
    # Compute metrics
    precisions, recalls, f1s = [], [], []
    for c in range(4):
        tp = cm[c, c]
        fp = cm[:, c].sum() - tp
        fn = cm[c, :].sum() - tp
        p = tp / (tp + fp) if tp + fp > 0 else 0.0
        r = tp / (tp + fn) if tp + fn > 0 else 0.0
        f1 = 2*p*r/(p+r) if p+r > 0 else 0.0
        precisions.append(p)
        recalls.append(r)
        f1s.append(f1)
        
    macro_f1 = np.mean([f for i, f in enumerate(f1s) if cm[i, :].sum() > 0])
    tot_gt = cm[:4, :].sum()
    weighted_f1 = sum(f * cm[i, :].sum() for i, f in enumerate(f1s)) / tot_gt if tot_gt > 0 else 0
    
    # MAE and signed count bias
    count_errors = [pred - gt for gt, pred in image_counts]
    mae = np.mean([abs(e) for e in count_errors])
    signed_bias = np.mean(count_errors)
    
    print(f"\n=======================================================")
    print(f" {m_name}")
    print(f"=======================================================")
    print(f"Total Predictions: {total_preds} | Preds by Class: {dict(by_cls)}")
    print(f"Counting MAE: {mae:.2f} | Signed Bias: {signed_bias:+.2f}")
    print(f"Macro F1: {macro_f1:.4f} | Weighted F1: {weighted_f1:.4f}")
    print("Per-Class Performance:")
    for c in range(4):
        print(f"  {class_names[c]:8} (GT={gt_counts[c]:3}): Prec={precisions[c]*100:5.1f}%, Rec={recalls[c]*100:5.1f}%, F1={f1s[c]:.4f}")
    print("5x5 Confusion Matrix:")
    labels = ['Fibre', 'Fragment', 'Film', 'Pellet', 'Background']
    for r in range(5):
        print(f"  {labels[r]:12} {cm[r,0]:4} {cm[r,1]:4} {cm[r,2]:4} {cm[r,3]:4} {cm[r,4]:4}")
