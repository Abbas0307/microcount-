import json
import cv2
import numpy as np

# Load ground truth
with open('data/real_user_uploads/ground_truth_annotations_1448x1086.json', 'r') as f:
    gt_data = json.load(f)

gt_particles = gt_data['verified_particles']
gt_pores = gt_data['ambiguous_or_substrate_pores']

import sys, os
sys.path.insert(0, os.path.abspath('.'))
from backend.experimental_segmentation import ExperimentalInstanceSegmentationEngine

img = cv2.imread('data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png')
instances, diag = ExperimentalInstanceSegmentationEngine.segment_and_analyze(img)

print(f"Total Ground Truth Verified Particles: {len(gt_particles)}")
print(f"Total Predicted Instances: {len(instances)}")

# Class mappings: 0: Fibre, 1: Fragment, 2: Film, 3: Pellet
classes = ["Fibre", "Fragment", "Film", "Pellet"]

# Calculate IoU matching between predicted instances and ground truth
# Matrix shape: (num_gt, num_pred)
iou_mat = np.zeros((len(gt_particles), len(instances)))

def box_iou(b1, b2):
    xA = max(b1[0], b2[0])
    yA = max(b1[1], b2[1])
    xB = min(b1[2], b2[2])
    yB = min(b1[3], b2[3])
    inter = max(0.0, xB - xA) * max(0.0, yB - yA)
    a1 = (b1[2] - b1[0]) * (b1[3] - b1[1])
    a2 = (b2[2] - b2[0]) * (b2[3] - b2[1])
    union = a1 + a2 - inter
    return inter / union if union > 0 else 0.0

for i, gt in enumerate(gt_particles):
    for j, pred in enumerate(instances):
        iou_mat[i, j] = box_iou(gt['bbox'], pred['bbox'])

# Match pairs with IoU >= 0.3
matched_gt = set()
matched_pred = set()

tp = {c: 0 for c in classes}
fp = {c: 0 for c in classes}
fn = {c: 0 for c in classes}

confusion_matrix = {c_true: {c_pred: 0 for c_pred in classes} for c_true in classes}

# Prioritize highest IoU matches
matches = []
for i in range(len(gt_particles)):
    for j in range(len(instances)):
        if iou_mat[i, j] >= 0.25:
            matches.append((iou_mat[i, j], i, j))

matches.sort(reverse=True, key=lambda x: x[0])

paired_pred = set()
paired_gt = set()

for iou, i, j in matches:
    if i in paired_gt or j in paired_pred:
        continue
    paired_gt.add(i)
    paired_pred.add(j)
    
    gt_cls = gt_particles[i]['class']
    pred_cls = instances[j]['class_name']
    
    if pred_cls in classes:
        confusion_matrix[gt_cls][pred_cls] += 1
        if gt_cls == pred_cls:
            tp[gt_cls] += 1
        else:
            fp[pred_cls] += 1
            fn[gt_cls] += 1

# Unpaired GT particles are False Negatives
for i, gt in enumerate(gt_particles):
    if i not in paired_gt:
        fn[gt['class']] += 1

# Unpaired Pred instances (excluding intentional Unclassified pores) are False Positives
for j, pred in enumerate(instances):
    if j not in paired_pred:
        p_cls = pred['class_name']
        if p_cls in classes:
            fp[p_cls] += 1

print("\n--- PER-CLASS CONFUSION MATRIX (True \\ Pred) ---")
header = "True \\ Pred | " + " | ".join([f"{c:>8}" for c in classes])
print(header)
print("-" * len(header))
for c_true in classes:
    row = f"{c_true:<11} | " + " | ".join([f"{confusion_matrix[c_true][c_pred]:>8}" for c_pred in classes])
    print(row)

print("\n--- OBJECT-LEVEL PRECISION, RECALL & F1 ---")
f1_list = []
for c in classes:
    prec = tp[c] / (tp[c] + fp[c]) if (tp[c] + fp[c]) > 0 else 0.0
    rec = tp[c] / (tp[c] + fn[c]) if (tp[c] + fn[c]) > 0 else 0.0
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) > 0 else 0.0
    f1_list.append(f1)
    print(f"{c:<10}: TP={tp[c]}, FP={fp[c]}, FN={fn[c]} | Prec={prec*100:5.1f}%, Rec={rec*100:5.1f}%, F1={f1:.3f}")

macro_f1 = np.mean(f1_list)
print(f"\nMacro F1 Score across all 4 morphologies: {macro_f1:.3f}")
print(f"Unclassified Substrate Pores Segregated: {sum(1 for p in instances if p['class_name'] == 'Unclassified')}")
