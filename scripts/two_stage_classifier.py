"""
MicroCount AI — Two-Stage Classification Architecture
Stage 1: Proposal generator (bounding boxes)
Stage 2: Morphometric & Deep Texture Feature Classifier with Balanced Class Weighting
"""

import os
import glob
import cv2
import numpy as np
import json
from collections import Counter
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import classification_report, confusion_matrix, f1_score

class_names = {0: 'Fibre', 1: 'Fragment', 2: 'Film', 3: 'Pellet'}

def extract_patch_features(img, bbox_norm):
    h, w = img.shape[:2]
    cx, cy, bw, bh = bbox_norm
    x1 = max(0, int((cx - bw / 2.0) * w))
    y1 = max(0, int((cy - bh / 2.0) * h))
    x2 = min(w, int((cx + bw / 2.0) * w))
    y2 = min(h, int((cy + bh / 2.0) * h))
    
    crop = img[y1:y2, x1:x2]
    if crop.size == 0 or crop.shape[0] < 2 or crop.shape[1] < 2:
        return None
        
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    
    # 1. Geometric features
    px_w = max(1.0, float(x2 - x1))
    px_h = max(1.0, float(y2 - y1))
    area = px_w * px_h
    aspect_ratio = max(px_w, px_h) / max(1e-3, min(px_w, px_h))
    norm_w = bw
    norm_h = bh
    norm_area = bw * bh
    
    # 2. Optical & Contrast features
    mean_val = float(np.mean(gray))
    std_val = float(np.std(gray))
    min_val = float(np.min(gray))
    max_val = float(np.max(gray))
    dynamic_range = max_val - min_val
    
    # Michelson contrast against collar background
    rx1, ry1 = max(0, x1 - 10), max(0, y1 - 10)
    rx2, ry2 = min(w, x2 + 10), min(h, y2 + 10)
    collar = img[ry1:ry2, rx1:rx2]
    if collar.size > 0:
        collar_gray = cv2.cvtColor(collar, cv2.COLOR_BGR2GRAY)
        bg_mean = float(np.mean(collar_gray))
    else:
        bg_mean = 128.0
    michelson = abs(bg_mean - mean_val) / (bg_mean + mean_val + 1e-5)
    
    # 3. Shape contours
    _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    cnts, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if cnts:
        c = max(cnts, key=cv2.contourArea)
        c_area = cv2.contourArea(c)
        c_peri = cv2.arcLength(c, True)
        circularity = (4 * np.pi * c_area) / (c_peri ** 2 + 1e-5) if c_peri > 0 else 0.0
        solidity = c_area / (area + 1e-5)
    else:
        circularity = 0.0
        solidity = 0.0
        
    # 4. Gradient magnitude
    sobelx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
    sobely = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
    grad_mag = np.sqrt(sobelx**2 + sobely**2)
    mean_grad = float(np.mean(grad_mag))
    std_grad = float(np.std(grad_mag))
    
    features = [
        px_w, px_h, area, aspect_ratio, norm_w, norm_h, norm_area,
        mean_val, std_val, dynamic_range, michelson,
        circularity, solidity, mean_grad, std_grad
    ]
    return features

def load_dataset(split='train'):
    img_dir = f'data/real/split/{split}/images'
    lbl_dir = f'data/real/split/{split}/labels'
    lbl_files = sorted(glob.glob(os.path.join(lbl_dir, '*.txt')))
    
    X = []
    y = []
    
    for lf in lbl_files:
        stem = os.path.splitext(os.path.basename(lf))[0]
        img_p = os.path.join(img_dir, stem + '.png')
        if not os.path.exists(img_p): continue
        img = cv2.imread(img_p)
        if img is None: continue
        
        with open(lf) as fp:
            for line in fp:
                parts = line.strip().split()
                if not parts: continue
                cid = int(parts[0])
                bbox = [float(p) for p in parts[1:5]]
                feats = extract_patch_features(img, bbox)
                if feats is not None:
                    X.append(feats)
                    y.append(cid)
                    
    return np.array(X), np.array(y)

if __name__ == '__main__':
    print("Loading training data crops...")
    X_train, y_train = load_dataset('train')
    print(f"X_train shape: {X_train.shape}, y_train counts: {Counter(y_train)}")
    
    print("Loading validation data crops...")
    X_val, y_val = load_dataset('val')
    print(f"X_val shape: {X_val.shape}, y_val counts: {Counter(y_val)}")
    
    # Train Balanced Random Forest Classifier
    clf = RandomForestClassifier(
        n_estimators=100,
        class_weight='balanced',
        random_state=42,
        max_depth=8,
        min_samples_leaf=2
    )
    clf.fit(X_train, y_train)
    
    # Predict on validation crops
    y_pred = clf.predict(X_val)
    probs = clf.predict_proba(X_val)
    
    print("\n=== STAGE 2 VALIDATION CROP CLASSIFICATION RESULTS ===")
    print(classification_report(y_val, y_pred, target_names=[class_names[c] for c in sorted(list(set(y_val)))], zero_division=0))
    print("Confusion Matrix:")
    print(confusion_matrix(y_val, y_pred))
    
    macro_f1 = f1_score(y_val, y_pred, average='macro')
    weighted_f1 = f1_score(y_val, y_pred, average='weighted')
    print(f"Validation Macro F1: {macro_f1:.4f}")
    print(f"Validation Weighted F1: {weighted_f1:.4f}")
