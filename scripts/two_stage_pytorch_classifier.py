"""
MicroCount AI — Stage 2 PyTorch Morphology Classifier
Trains a neural patch classifier with balanced class weighting on particle crops.
"""

import os
import glob
import cv2
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from collections import Counter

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
    
    px_w = max(1.0, float(x2 - x1))
    px_h = max(1.0, float(y2 - y1))
    area = px_w * px_h
    aspect_ratio = max(px_w, px_h) / max(1e-3, min(px_w, px_h))
    
    mean_val = float(np.mean(gray))
    std_val = float(np.std(gray))
    dynamic_range = float(np.max(gray) - np.min(gray))
    
    rx1, ry1 = max(0, x1 - 10), max(0, y1 - 10)
    rx2, ry2 = min(w, x2 + 10), min(h, y2 + 10)
    collar = img[ry1:ry2, rx1:rx2]
    bg_mean = float(np.mean(cv2.cvtColor(collar, cv2.COLOR_BGR2GRAY))) if collar.size > 0 else 128.0
    michelson = abs(bg_mean - mean_val) / (bg_mean + mean_val + 1e-5)
    
    _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    cnts, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if cnts:
        c = max(cnts, key=cv2.contourArea)
        c_area = cv2.contourArea(c)
        c_peri = cv2.arcLength(c, True)
        circularity = (4 * np.pi * c_area) / (c_peri ** 2 + 1e-5) if c_peri > 0 else 0.0
    else:
        circularity = 0.0
        
    sobelx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
    sobely = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
    mean_grad = float(np.mean(np.sqrt(sobelx**2 + sobely**2)))
    
    features = [
        px_w / 416.0, px_h / 416.0, area / (416.0 * 416.0), aspect_ratio / 10.0,
        mean_val / 255.0, std_val / 255.0, dynamic_range / 255.0, michelson,
        circularity, mean_grad / 100.0
    ]
    return features

def load_dataset(split='train'):
    img_dir = f'data/real/split/{split}/images'
    lbl_dir = f'data/real/split/{split}/labels'
    lbl_files = sorted(glob.glob(os.path.join(lbl_dir, '*.txt')))
    
    X, y = [], []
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
    return np.array(X, dtype=np.float32), np.array(y, dtype=np.int64)

class MorphologyMLP(nn.Module):
    def __init__(self, in_features=10, num_classes=4):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(in_features, 64),
            nn.BatchNorm1d(64),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(64, 32),
            nn.BatchNorm1d(32),
            nn.ReLU(),
            nn.Linear(32, num_classes)
        )
    def forward(self, x):
        return self.net(x)

if __name__ == '__main__':
    torch.manual_seed(42)
    np.random.seed(42)
    
    X_train, y_train = load_dataset('train')
    X_val, y_val = load_dataset('val')
    print(f"Training samples: {len(X_train)}, Val samples: {len(X_val)}")
    
    # Compute inverse-frequency class weights
    train_counts = Counter(y_train)
    total_samples = len(y_train)
    weights = []
    for c in range(4):
        cnt = max(1, train_counts.get(c, 1))
        # Smooth inverse class frequency
        w = total_samples / (4.0 * cnt)
        weights.append(min(20.0, w)) # Clip max weight to prevent exploding gradient
        print(f"  Class {c} ({class_names[c]}): count={cnt}, weight={weights[-1]:.2f}")
        
    weights_tensor = torch.tensor(weights, dtype=torch.float32)
    
    # Standardize features
    mean = X_train.mean(axis=0)
    std = X_train.std(axis=0) + 1e-6
    X_train_norm = (X_train - mean) / std
    X_val_norm = (X_val - mean) / std
    
    model = MorphologyMLP(in_features=10, num_classes=4)
    criterion = nn.CrossEntropyLoss(weight=weights_tensor)
    optimizer = optim.AdamW(model.parameters(), lr=0.005, weight_decay=1e-4)
    
    t_X = torch.from_numpy(X_train_norm)
    t_y = torch.from_numpy(y_train)
    v_X = torch.from_numpy(X_val_norm)
    v_y = torch.from_numpy(y_val)
    
    # Train for 50 epochs
    best_loss = 999.0
    for epoch in range(50):
        model.train()
        optimizer.zero_grad()
        out = model(t_X)
        loss = criterion(out, t_y)
        loss.backward()
        optimizer.step()
        
    model.eval()
    with torch.no_grad():
        val_logits = model(v_X)
        val_preds = torch.argmax(val_logits, dim=1).numpy()
        val_probs = torch.softmax(val_logits, dim=1).numpy()
        
    # Compute confusion matrix and metrics manually
    cm = np.zeros((4, 4), dtype=int)
    for gt, pred in zip(y_val, val_preds):
        cm[gt, pred] += 1
        
    print("\n=== STAGE 2 VALIDATION CONFUSION MATRIX (GT x Pred) ===")
    print("      Fibre  Fragment  Film  Pellet")
    for r in range(4):
        print(f"{class_names[r]:8} {cm[r,0]:5}  {cm[r,1]:8}  {cm[r,2]:4}  {cm[r,3]:6}")
        
    print("\n=== PER-CLASS METRICS ON VALIDATION ===")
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
        gt_count = cm[c, :].sum()
        print(f"{class_names[c]:8} (GT={gt_count:2}): Prec={prec*100:5.1f}%, Rec={rec*100:5.1f}%, F1={f1:.4f}")
        
    macro_f1 = np.mean([f for i, f in enumerate(f1s) if cm[i, :].sum() > 0]) # only active GT classes
    val_total = len(y_val)
    weighted_f1 = sum(f * cm[i, :].sum() for i, f in enumerate(f1s)) / val_total
    print(f"\nActive Macro F1:    {macro_f1:.4f}")
    print(f"Weighted F1:        {weighted_f1:.4f}")
    
    # Save checkpoint
    os.makedirs('models/runs', exist_ok=True)
    save_path = 'models/microcount_morphology_stage2_classifier.pt'
    torch.save({
        'model_state_dict': model.state_dict(),
        'feature_mean': mean,
        'feature_std': std,
        'weights': weights,
        'val_cm': cm.tolist(),
        'val_macro_f1': float(macro_f1),
        'val_weighted_f1': float(weighted_f1)
    }, save_path)
    print(f"Saved Stage 2 model to: {save_path}")
