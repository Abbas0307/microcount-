#!/usr/bin/env python3
"""
MICROCOUNT AI — Advanced 4-Class Morphology Crop Classifier Training
Architecture: MicroMorphNet (Deep Convolutional Feature Extractor + Contextual Head)
Input: 64x64 RGB particle crop with surrounding context
Classes: 0: Fibre, 1: Fragment, 2: Film, 3: Pellet
Key techniques:
- Class-weighted CrossEntropyLoss
- Balanced minority-class sampling
- Microscopy data augmentation (rotations, flips, contrast/brightness jitter)
- Independent validation evaluation
"""

import os
import glob
import cv2
import math
import random
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from collections import Counter

# Set random seeds
torch.manual_seed(42)
np.random.seed(42)
random.seed(42)

CLASSES = ["Fibre", "Fragment", "Film", "Pellet"]

class MicroMorphNet(nn.Module):
    """Deep Convolutional Neural Network for microscopy particle crop morphology classification."""
    def __init__(self, num_classes=4):
        super().__init__()
        self.features = nn.Sequential(
            # Block 1
            nn.Conv2d(3, 32, kernel_size=3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
            nn.Conv2d(32, 32, kernel_size=3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2), # 32x32

            # Block 2
            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.Conv2d(64, 64, kernel_size=3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2), # 16x16

            # Block 3
            nn.Conv2d(64, 128, kernel_size=3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(inplace=True),
            nn.AdaptiveAvgPool2d((4, 4)) # 128 x 4 x 4 = 2048
        )
        self.classifier = nn.Sequential(
            nn.Flatten(),
            nn.Dropout(0.35),
            nn.Linear(128 * 4 * 4, 128),
            nn.BatchNorm1d(128),
            nn.ReLU(inplace=True),
            nn.Dropout(0.25),
            nn.Linear(128, num_classes)
        )

    def forward(self, x):
        feat = self.features(x)
        logits = self.classifier(feat)
        return logits


def extract_crops_from_yolo_dir(img_dir, lbl_dir, pad_ratio=0.15):
    """Extracts RGB crops with spatial context from YOLO annotations."""
    crops = []
    labels = []
    
    lbl_files = sorted(glob.glob(os.path.join(lbl_dir, "*.txt")))
    for lf in lbl_files:
        stem = os.path.splitext(os.path.basename(lf))[0]
        # find matching image
        img_p = None
        for ext in [".png", ".jpg", ".jpeg"]:
            cand = os.path.join(img_dir, stem + ext)
            if os.path.exists(cand):
                img_p = cand
                break
        if not img_p:
            continue
        
        img = cv2.imread(img_p)
        if img is None:
            continue
        h, w = img.shape[:2]
        
        with open(lf, "r", encoding="utf-8") as fp:
            for line in fp:
                parts = line.strip().split()
                if len(parts) < 5:
                    continue
                cid = int(parts[0])
                if not (0 <= cid < 4):
                    continue
                cx, cy, bw, bh = float(parts[1]), float(parts[2]), float(parts[3]), float(parts[4])
                
                # Expand box with context
                bx1 = max(0, int((cx - bw / 2.0 - bw * pad_ratio) * w))
                by1 = max(0, int((cy - bh / 2.0 - bh * pad_ratio) * h))
                bx2 = min(w, int((cx + bw / 2.0 + bw * pad_ratio) * w))
                by2 = min(h, int((cy + bh / 2.0 + bh * pad_ratio) * h))
                
                if bx2 - bx1 < 4 or by2 - by1 < 4:
                    continue
                crop = img[by1:by2, bx1:bx2]
                resized = cv2.resize(crop, (64, 64), interpolation=cv2.INTER_AREA)
                crops.append(resized)
                labels.append(cid)
                
    return crops, labels


class CropDataset(Dataset):
    def __init__(self, crops, labels, is_train=True):
        self.crops = crops
        self.labels = labels
        self.is_train = is_train

    def __len__(self):
        return len(self.crops)

    def __getitem__(self, idx):
        img = self.crops[idx].copy()
        
        if self.is_train:
            # Data augmentations
            if random.random() > 0.5:
                img = cv2.flip(img, 1) # horizontal flip
            if random.random() > 0.5:
                img = cv2.flip(img, 0) # vertical flip
            rot_k = random.choice([0, 1, 2, 3])
            if rot_k > 0:
                img = np.rot90(img, rot_k)
            # Slight brightness jitter
            if random.random() > 0.5:
                factor = random.uniform(0.85, 1.15)
                img = np.clip(img.astype(np.float32) * factor, 0, 255).astype(np.uint8)
                
        # Normalize to [-1, 1]
        tensor = torch.from_numpy(img.transpose(2, 0, 1).astype(np.float32) / 127.5 - 1.0)
        return tensor, self.labels[idx]


def train_classifier():
    print("=== Training MicroMorphNet 4-Class Morphology Classifier ===")
    
    # 1. Load real training crops
    train_crops, train_labels = extract_crops_from_yolo_dir(
        "data/real/split/train/images",
        "data/real/split/train/labels"
    )
    val_crops, val_labels = extract_crops_from_yolo_dir(
        "data/real/split/val/images",
        "data/real/split/val/labels"
    )
    
    print(f"Loaded {len(train_crops)} train crops, {len(val_crops)} val crops.")
    print("Raw train class distribution:", Counter(train_labels))
    print("Raw val class distribution:", Counter(val_labels))
    
    # Class counts
    train_counts = Counter(train_labels)
    total_train = len(train_labels)
    
    # Inverse-frequency class weights
    weights = []
    for c in range(4):
        cnt = train_counts.get(c, 1)
        w = total_train / (4.0 * cnt)
        weights.append(w)
    weights_t = torch.tensor(weights, dtype=torch.float32)
    print("Computed class weights:", [round(w, 2) for w in weights])
    
    # Balanced minority class oversampling for training set
    max_count = max(train_counts.values())
    balanced_crops = []
    balanced_labels = []
    for c in range(4):
        c_indices = [i for i, lbl in enumerate(train_labels) if lbl == c]
        if not c_indices:
            continue
        # Sample with replacement up to target count
        target = min(800, max(150, max_count // 2))
        sampled_indices = np.random.choice(c_indices, size=target, replace=True)
        for idx in sampled_indices:
            balanced_crops.append(train_crops[idx])
            balanced_labels.append(c)
            
    print("Balanced training samples:", len(balanced_crops), Counter(balanced_labels))
    
    train_dataset = CropDataset(balanced_crops, balanced_labels, is_train=True)
    val_dataset = CropDataset(val_crops, val_labels, is_train=False)
    
    train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=32, shuffle=False)
    
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print("Training on device:", device)
    
    model = MicroMorphNet(num_classes=4).to(device)
    criterion = nn.CrossEntropyLoss(weight=weights_t.to(device))
    optimizer = optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)
    scheduler = optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=35)
    
    best_macro_f1 = 0.0
    best_state = None
    best_epoch = 0
    
    for epoch in range(1, 36):
        model.train()
        total_loss = 0.0
        for x, y in train_loader:
            x, y = x.to(device), y.to(device)
            optimizer.zero_grad()
            out = model(x)
            loss = criterion(out, y)
            loss.backward()
            optimizer.step()
            total_loss += loss.item() * len(y)
        scheduler.step()
        
        train_loss = total_loss / len(train_dataset)
        
        # Validation
        model.eval()
        all_preds = []
        all_targets = []
        with torch.no_grad():
            for x, y in val_loader:
                x = x.to(device)
                out = model(x)
                preds = torch.argmax(out, dim=1).cpu().numpy()
                all_preds.extend(preds)
                all_targets.extend(y.numpy())
                
        all_preds = np.array(all_preds)
        all_targets = np.array(all_targets)
        
        # Compute macro F1
        f1s = []
        for c in range(4):
            tp = np.sum((all_preds == c) & (all_targets == c))
            fp = np.sum((all_preds == c) & (all_targets != c))
            fn = np.sum((all_preds != c) & (all_targets == c))
            p = tp / (tp + fp) if (tp + fp) > 0 else 0.0
            r = tp / (tp + fn) if (tp + fn) > 0 else 0.0
            f1 = (2 * p * r) / (p + r) if (p + r) > 0 else 0.0
            f1s.append(f1)
            
        macro_f1 = np.mean(f1s)
        acc = np.mean(all_preds == all_targets)
        
        if macro_f1 > best_macro_f1 or epoch == 1:
            best_macro_f1 = macro_f1
            best_state = model.state_dict().copy()
            best_epoch = epoch
            
        if epoch % 5 == 0 or epoch == 35:
            print(f"Epoch {epoch:02d}/35: Loss={train_loss:.4f}, Val Acc={acc:.4f}, Macro F1={macro_f1:.4f} (F1s: {[round(f, 3) for f in f1s]})")
            
    print(f"\nBest Epoch {best_epoch}: Macro F1 = {best_macro_f1:.4f}")
    
    # Save checkpoint
    out_path = "models/microcount_morphology_classifier_v2.pt"
    save_data = {
        "model_state_dict": best_state,
        "classes": CLASSES,
        "input_size": (64, 64),
        "best_epoch": best_epoch,
        "best_macro_f1": float(best_macro_f1),
        "class_weights": weights,
        "version": "v2.0.0-crop-morphnet"
    }
    torch.save(save_data, out_path)
    print(f"Saved new checkpoint to: {out_path} ({os.path.getsize(out_path)} bytes)")

if __name__ == "__main__":
    train_classifier()
