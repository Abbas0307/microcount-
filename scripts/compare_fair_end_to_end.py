"""
MicroCount AI — Fair End-to-End Comparison Script
Directly compares Candidate v3, Exp Balanced YOLO, and Two-Stage Pipeline
on identical validation images (N=21, 68 GT particles) under identical IoU=0.40 and conf=0.05.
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
from scripts.evaluate_two_stage_pipeline import load_ground_truth, compute_iou

class_names = {0: 'Fibre', 1: 'Fragment', 2: 'Film', 3: 'Pellet'}
val_dir = 'data/real_with_hard_negatives/val'
gt_data = load_ground_truth(val_dir)

# 1. Candidate v3
m_v3 = YOLO('models/microcount_yolo_real_v3_robust.pt')
# 2. Exp Balanced YOLO
m_bal = YOLO('models/microcount_yolo_exp_balanced.pt')
# 3. Two-Stage: Stage 1 (v3) + Stage 2 (MorphologyMLP)
ckpt = torch.load('models/microcount_morphology_stage2_classifier.pt', weights_only=False)
clf = MorphologyMLP(in_features=10, num_classes=4)
clf.load_state_dict(ckpt['model_state_dict'])
clf.eval()
feat_mean, feat_std = ckpt['feature_mean'], ckpt['feature_std']

def evaluate_model(model_type):
    cm = np.zeros((5, 5), dtype=int)
    total_proposals = 0
    ious = []
    unclassified_count = 0
    rejected_count = 0
    
    for img_p, gt_boxes in gt_data.items():
        img = cv2.imread(img_p)
        h, w = img.shape[:2]
        
        # Raw inference
        if model_type in ['v3', 'two_stage']:
            raw_dets = extract_yolo_predictions_with_scores(m_v3, img, conf_thresh=0.005)
        else: # bal
            raw_dets = extract_yolo_predictions_with_scores(m_bal, img, conf_thresh=0.005)
            
        # Count rejected below 0.05
        for d in raw_dets:
            if d['confidence'] < 0.05:
                rejected_count += 1
                
        dets = [d for d in raw_dets if d['confidence'] >= 0.05]
        total_proposals += len(dets)
        
        # Process Two-stage if applicable
        if model_type == 'two_stage':
            for d in dets:
                bx1, by1, bx2, by2 = d['bbox']
                cx_n = ((bx1 + bx2) / 2.0) / w
                cy_n = ((by1 + by2) / 2.0) / h
                w_n = (bx2 - bx1) / w
                h_n = (by2 - by1) / h
                feats = extract_patch_features(img, [cx_n, cy_n, w_n, h_n])
                if feats is not None:
                    f_norm = (np.array(feats, dtype=np.float32) - feat_mean) / feat_std
                    with torch.no_grad():
                        logits = clf(torch.from_numpy(f_norm).unsqueeze(0))
                        probs = torch.softmax(logits, dim=1).numpy()[0]
                        top_sc = float(np.max(probs))
                        sorted_p = sorted(probs, reverse=True)
                        margin = sorted_p[0] - sorted_p[1]
                        if top_sc < 0.15 or margin < 0.05:
                            unclassified_count += 1
                        d['class_id'] = int(np.argmax(probs))
                        d['confidence'] = top_sc
                else:
                    unclassified_count += 1
        else:
            for d in dets:
                if d.get('classification_status') == 'AMBIGUOUS_UNCLASSIFIED':
                    unclassified_count += 1
                    
        matched_gt = set()
        for d in dets:
            cid = d['class_id']
            bbox = d['bbox']
            best_iou, best_idx = 0.0, -1
            for g_idx, g in enumerate(gt_boxes):
                if g_idx in matched_gt: continue
                iou = compute_iou(bbox, g['bbox'])
                if iou > best_iou: best_iou, best_idx = iou, g_idx
            if best_iou >= 0.40:
                matched_gt.add(best_idx)
                cm[gt_boxes[best_idx]['class_id'], cid] += 1
                ious.append(best_iou)
            else:
                cm[4, cid] += 1
        for g_idx, g in enumerate(gt_boxes):
            if g_idx not in matched_gt: cm[g['class_id'], 4] += 1
            
    # Metrics
    precisions, recalls, f1s = [], [], []
    for c in range(4):
        tp = cm[c, c]
        fp = cm[:, c].sum() - tp
        fn = cm[c, :].sum() - tp
        p = tp / (tp + fp) if tp + fp > 0 else 0.0
        r = tp / (tp + fn) if tp + fn > 0 else 0.0
        f1 = 2*p*r/(p+r) if p+r > 0 else 0.0
        precisions.append(p); recalls.append(r); f1s.append(f1)
        
    macro_f1 = np.mean([f1s[i] for i in [1, 2, 3]]) # active classes
    weighted_f1 = (54*f1s[1] + 5*f1s[2] + 9*f1s[3]) / 68
    tp_tot = sum(cm[i, i] for i in range(4))
    fp_tot = cm[4, :4].sum() + sum(cm[i, :4].sum() - cm[i, i] for i in range(4))
    fn_tot = cm[:4, 4].sum()
    micro_p = tp_tot / (tp_tot + fp_tot) if tp_tot + fp_tot > 0 else 0.0
    micro_r = tp_tot / (tp_tot + fn_tot) if tp_tot + fn_tot > 0 else 0.0
    micro_f1 = 2*micro_p*micro_r/(micro_p+micro_r) if micro_p+micro_r > 0 else 0.0
    mean_iou = np.mean(ious) if ious else 0.0
    
    return {
        'cm': cm,
        'precisions': precisions,
        'recalls': recalls,
        'f1s': f1s,
        'macro_f1': macro_f1,
        'weighted_f1': weighted_f1,
        'micro_p': micro_p,
        'micro_r': micro_r,
        'micro_f1': micro_f1,
        'total_proposals': total_proposals,
        'unclassified_count': unclassified_count,
        'rejected_count': rejected_count,
        'mean_iou': mean_iou,
        'matched_particles': len(ious)
    }

print("Running Fair End-to-End Evaluation on Validation Split (21 images, 68 GT)...")
res_v3 = evaluate_model('v3')
res_bal = evaluate_model('bal')
res_two = evaluate_model('two_stage')

print("\n=== FAIR COMPARISON SUMMARY TABLE ===")
print("Metric                         Candidate v3      Balanced YOLO     Two-Stage Pipeline")
print("-------------------------------------------------------------------------------------")
print(f"Total AI Proposals (>=0.05)    {res_v3['total_proposals']:12d}      {res_bal['total_proposals']:12d}      {res_two['total_proposals']:12d}")
print(f"Matched Particles (IoU>=0.40)  {res_v3['matched_particles']:12d}      {res_bal['matched_particles']:12d}      {res_two['matched_particles']:12d}")
print(f"Mean Localization IoU          {res_v3['mean_iou']:12.3f}      {res_bal['mean_iou']:12.3f}      {res_two['mean_iou']:12.3f}")
print(f"Rejected Candidates (<0.05)    {res_v3['rejected_count']:12d}      {res_bal['rejected_count']:12d}      {res_two['rejected_count']:12d}")
print(f"Unclassified / Ambiguous       {res_v3['unclassified_count']:12d}      {res_bal['unclassified_count']:12d}      {res_two['unclassified_count']:12d}")
print(f"Micro Precision                {res_v3['micro_p']*100:11.1f}%      {res_bal['micro_p']*100:11.1f}%      {res_two['micro_p']*100:11.1f}%")
print(f"Micro Recall                   {res_v3['micro_r']*100:11.1f}%      {res_bal['micro_r']*100:11.1f}%      {res_two['micro_r']*100:11.1f}%")
print(f"Micro F1-Score                 {res_v3['micro_f1']:12.4f}      {res_bal['micro_f1']:12.4f}      {res_two['micro_f1']:12.4f}")
print(f"Active Macro F1                {res_v3['macro_f1']:12.4f}      {res_bal['macro_f1']:12.4f}      {res_two['macro_f1']:12.4f}")
print(f"Support-Weighted F1            {res_v3['weighted_f1']:12.4f}      {res_bal['weighted_f1']:12.4f}      {res_two['weighted_f1']:12.4f}")
print("-------------------------------------------------------------------------------------")
print("Per-Class Recall / Precision / F1:")
for c in range(4):
    print(f"  {class_names[c]:8}:")
    print(f"     Candidate v3:    Rec={res_v3['recalls'][c]*100:5.1f}%, Prec={res_v3['precisions'][c]*100:5.1f}%, F1={res_v3['f1s'][c]:.4f}")
    print(f"     Balanced YOLO:   Rec={res_bal['recalls'][c]*100:5.1f}%, Prec={res_bal['precisions'][c]*100:5.1f}%, F1={res_bal['f1s'][c]:.4f}")
    print(f"     Two-Stage:       Rec={res_two['recalls'][c]*100:5.1f}%, Prec={res_two['precisions'][c]*100:5.1f}%, F1={res_two['f1s'][c]:.4f}")
