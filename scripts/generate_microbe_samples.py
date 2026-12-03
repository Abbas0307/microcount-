"""
MicroCount AI - Microbial Image Generator
Generates realistic brightfield & phase-contrast optical micrographs of:
1. Bacilli (Rod bacteria - E. coli / Lactobacillus style)
2. Cocci clusters (Spherical bacteria - Staphylococcus / Micrococcus)
3. Diatoms & Microalgae (Chlorella & pennate freshwater diatoms)
4. Mixed bio-culture (Microbes + biofouling background)
"""

import os
from pathlib import Path
import numpy as np
import cv2

DATA_DIR = Path(r"d:\Microcount AI\data\microbes")
DATA_DIR.mkdir(parents=True, exist_ok=True)

def generate_bacilli_micrograph(w=1280, h=960, filename="microbe_bacilli_culture_1000x.png"):
    np.random.seed(42)
    # Background: Optical brightfield with mild illumination gradient & condenser ring
    img = np.full((h, w, 3), 232, dtype=np.uint8)
    # Add subtle illumination falloff
    y_coords, x_coords = np.ogrid[:h, :w]
    center_y, center_x = h / 2, w / 2
    dist_from_center = np.sqrt((x_coords - center_x)**2 + (y_coords - center_y)**2)
    max_dist = np.sqrt(center_x**2 + center_y**2)
    falloff = 1.0 - 0.15 * (dist_from_center / max_dist)
    for c in range(3):
        img[:, :, c] = np.clip(img[:, :, c] * falloff, 0, 255).astype(np.uint8)
    
    # Slight slide texture noise
    noise = np.random.normal(0, 3, (h, w)).astype(np.float32)
    img = np.clip(img.astype(np.float32) + noise[:, :, None], 0, 255).astype(np.uint8)
    
    # Generate ~45 distinct bacilli (rods)
    for i in range(45):
        cx = np.random.randint(80, w - 80)
        cy = np.random.randint(80, h - 80)
        angle = np.random.uniform(0, 180)
        rod_length = np.random.randint(22, 55)
        rod_width = np.random.randint(7, 14)
        
        # Crystal violet / Gram rod staining: deep purple-blue or phase-contrast dark refractive edge
        is_gram_pos = (i % 3 != 0)
        if is_gram_pos:
            color = (np.random.randint(75, 115), np.random.randint(30, 60), np.random.randint(110, 160))
        else: # Gram-negative pink/amber
            color = (np.random.randint(110, 140), np.random.randint(80, 110), np.random.randint(180, 230))
            
        # Draw rod as rounded capsule
        rot_mat = cv2.getRotationMatrix2D((cx, cy), angle, 1.0)
        pts = cv2.ellipse2Poly((cx, cy), (rod_length // 2, rod_width // 2), int(angle), 0, 360, 5)
        cv2.fillPoly(img, [pts], color)
        
        # Refractive halo around rod
        cv2.polylines(img, [pts], True, (max(0, color[0] - 30), max(0, color[1] - 30), max(0, color[2] - 30)), 1)
        
        # Specular light highlight along core
        core_pts = cv2.ellipse2Poly((cx, cy), (max(1, (rod_length // 2) - 4), max(1, (rod_width // 2) - 2)), int(angle), 0, 360, 10)
        cv2.polylines(img, [core_pts], False, (min(255, color[0] + 40), min(255, color[1] + 40), min(255, color[2] + 40)), 1)

    cv2.imwrite(str(DATA_DIR / filename), img)
    print(f"[OK] Saved {filename}")

def generate_cocci_clusters(w=1280, h=960, filename="microbe_cocci_staph_cluster.png"):
    np.random.seed(101)
    # Phase contrast grayish background
    img = np.full((h, w, 3), 218, dtype=np.uint8)
    
    # Generate 6 major colonies / clusters
    cluster_centers = [
        (280, 260), (450, 680), (820, 340), (950, 720), (600, 480), (1100, 220)
    ]
    for ccx, ccy in cluster_centers:
        num_cells = np.random.randint(20, 50)
        for _ in range(num_cells):
            offset_x = int(np.random.normal(0, 35))
            offset_y = int(np.random.normal(0, 35))
            cx = np.clip(ccx + offset_x, 30, w - 30)
            cy = np.clip(ccy + offset_y, 30, h - 30)
            radius = np.random.randint(6, 11)
            
            # Gold-amber Staph or deep violet Micrococcus
            color = (np.random.randint(40, 70), np.random.randint(120, 160), np.random.randint(180, 220))
            cv2.circle(img, (cx, cy), radius, color, -1)
            # Edge
            cv2.circle(img, (cx, cy), radius, (max(0, color[0]-25), max(0, color[1]-25), max(0, color[2]-25)), 1)
            # Central highlight
            cv2.circle(img, (cx - 2, cy - 2), max(1, radius // 3), (240, 240, 240), -1)

    # Some free scattered individuals
    for _ in range(35):
        cx = np.random.randint(40, w - 40)
        cy = np.random.randint(40, h - 40)
        radius = np.random.randint(5, 9)
        color = (50, 140, 200)
        cv2.circle(img, (cx, cy), radius, color, -1)
        cv2.circle(img, (cx, cy), radius, (30, 90, 150), 1)

    cv2.imwrite(str(DATA_DIR / filename), img)
    print(f"[OK] Saved {filename}")

def generate_microalgae_diatoms(w=1280, h=960, filename="microbe_algae_diatoms_freshwater.png"):
    np.random.seed(777)
    # Freshwater light greenish tint background
    img = np.full((h, w, 3), 228, dtype=np.uint8)
    img[:, :, 0] = 220 # B
    img[:, :, 1] = 236 # G
    img[:, :, 2] = 224 # R
    
    # 1. Spherical Chlorella green microalgae
    for _ in range(30):
        cx = np.random.randint(50, w - 50)
        cy = np.random.randint(50, h - 50)
        radius = np.random.randint(12, 24)
        # Chlorophyll bright green
        color = (np.random.randint(40, 70), np.random.randint(160, 210), np.random.randint(50, 90))
        cv2.circle(img, (cx, cy), radius, color, -1)
        cv2.circle(img, (cx, cy), radius, (20, 100, 30), 2)
        # Chloroplast interior pattern
        cv2.circle(img, (cx + 3, cy - 2), radius // 2, (min(255, color[0]+20), min(255, color[1]+30), color[2]), -1)

    # 2. Elongated Pennate Diatoms (Silica glass frustules with golden brown plastids)
    for _ in range(16):
        cx = np.random.randint(80, w - 80)
        cy = np.random.randint(80, h - 80)
        angle = np.random.uniform(0, 180)
        d_len = np.random.randint(65, 120)
        d_w = np.random.randint(14, 22)
        
        pts = cv2.ellipse2Poly((cx, cy), (d_len // 2, d_w // 2), int(angle), 0, 360, 5)
        # Silica shell golden-amber
        cv2.fillPoly(img, [pts], (45, 125, 185))
        cv2.polylines(img, [pts], True, (25, 75, 135), 2)
        # Raphe slit down center
        rad = np.deg2rad(angle)
        dx = int((d_len // 2 - 8) * np.cos(rad))
        dy = int((d_len // 2 - 8) * np.sin(rad))
        cv2.line(img, (cx - dx, cy - dy), (cx + dx, cy + dy), (15, 50, 100), 1)

    cv2.imwrite(str(DATA_DIR / filename), img)
    print(f"[OK] Saved {filename}")

if __name__ == "__main__":
    generate_bacilli_micrograph()
    generate_cocci_clusters()
    generate_microalgae_diatoms()
    print("[SUCCESS] All reference microbial micrographs created.")
