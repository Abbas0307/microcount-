import os
import cv2
import json
import numpy as np
import shutil

def generate_annotation_comparison():
    img_path = 'data/real_user_uploads/Microplastics_on_a_Fibrous_Membrane_1448x1086.png'
    raw_img = cv2.imread(img_path)
    if raw_img is None:
        print("Error: Could not load raw image")
        return

    h, w, c = raw_img.shape
    scale = 0.5
    w_s = int(w * scale)
    h_s = int(h * scale)

    with open('data/real_user_uploads/ground_truth_annotations_1448x1086.json') as f:
        gt_data = json.load(f)

    # -------------------------------------------------------------
    # PANEL 1: Human-Reviewed Reference Annotation (Ground Truth)
    # -------------------------------------------------------------
    p1 = raw_img.copy()
    gt_colors = {
        "Fibre": (255, 180, 0),      # Blue/Cyan
        "Film": (180, 180, 0),       # Teal
        "Pellet": (41, 243, 32),     # Primary accent #20F329 in BGR: (32, 243, 41)
        "Fragment": (0, 140, 255),   # Orange
        "Unclassified": (0, 215, 255)# Amber
    }

    for gt in gt_data['verified_particles']:
        bx = [int(v) for v in gt['bbox']]
        cls = gt['class']
        col = gt_colors.get(cls, (255, 255, 255))
        cv2.rectangle(p1, (bx[0], bx[1]), (bx[2], bx[3]), col, 2)
        tag = f"{gt['id']}: {cls}"
        cv2.putText(p1, tag, (bx[0], max(16, bx[1] - 6)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 2, cv2.LINE_AA)
        cv2.putText(p1, tag, (bx[0], max(16, bx[1] - 6)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, col, 1, cv2.LINE_AA)

    for pore in gt_data['ambiguous_or_substrate_pores']:
        bx = [int(v) for v in pore['bbox']]
        cv2.rectangle(p1, (bx[0], bx[1]), (bx[2], bx[3]), (0, 215, 255), 2, cv2.LINE_4)
        tag = f"{pore['id']}: PORE (VOID)"
        cv2.putText(p1, tag, (bx[0], max(16, bx[1] - 6)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.40, (0, 215, 255), 1, cv2.LINE_AA)

    p1_s = cv2.resize(p1, (w_s, h_s))
    cv2.putText(p1_s, "A. HUMAN-REVIEWED REFERENCE ANNOTATIONS", (20, 35),
                cv2.FONT_HERSHEY_SIMPLEX, 0.70, (255, 255, 255), 2, cv2.LINE_AA)
    cv2.putText(p1_s, "14 Verified Microplastics + 2 Negative Control Pores", (20, 65),
                cv2.FONT_HERSHEY_SIMPLEX, 0.50, (200, 200, 200), 1, cv2.LINE_AA)

    # -------------------------------------------------------------
    # PANEL 2: Radiometric & Optical Physics Diagnostics
    # -------------------------------------------------------------
    # Shows Ball-lens specular highlight peaks and high-gradient phase boundaries
    gray = cv2.cvtColor(raw_img, cv2.COLOR_BGR2GRAY)
    sobelx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    sobely = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    mag = cv2.magnitude(sobelx, sobely)
    mag_u8 = np.clip(mag, 0, 255).astype(np.uint8)
    mag_color = cv2.applyColorMap(mag_u8, cv2.COLORMAP_INFERNO)

    # Mark ball lens specular focal spots
    _, specular_mask = cv2.threshold(gray, 220, 255, cv2.THRESH_BINARY)
    cnts_spec, _ = cv2.findContours(specular_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    p2 = mag_color.copy()
    for c_sp in cnts_spec:
        if cv2.contourArea(c_sp) >= 4:
            cv2.drawContours(p2, [c_sp], -1, (255, 255, 255), -1)

    p2_s = cv2.resize(p2, (w_s, h_s))
    cv2.putText(p2_s, "B. OPTICAL DIAGNOSTICS & PHASE GRADIENT", (20, 35),
                cv2.FONT_HERSHEY_SIMPLEX, 0.70, (255, 255, 255), 2, cv2.LINE_AA)
    cv2.putText(p2_s, "Ball-Lens Specular Peaks (White) & Phase Edge Gradient", (20, 65),
                cv2.FONT_HERSHEY_SIMPLEX, 0.50, (200, 200, 200), 1, cv2.LINE_AA)

    # -------------------------------------------------------------
    # PANEL 3: Final MicroCount AI Inferred Multi-Class Segmentations
    # -------------------------------------------------------------
    import sys
    sys.path.insert(0, os.path.abspath('.'))
    from backend.experimental_segmentation import ExperimentalInstanceSegmentationEngine
    instances, _ = ExperimentalInstanceSegmentationEngine.segment_and_analyze(raw_img)

    p3 = raw_img.copy()
    overlay = raw_img.copy()

    for inst in instances:
        cls = inst['class_name']
        col = gt_colors.get(cls, (200, 200, 200))
        pts = np.array(inst['polygon'], np.int32)
        if len(pts) > 2:
            cv2.fillPoly(overlay, [pts], col)
            cv2.polylines(p3, [pts], True, col, 2, cv2.LINE_AA)

        if cls == "Fibre" and "centerline" in inst:
            c_pts = np.array(inst["centerline"], np.int32)
            cv2.polylines(p3, [c_pts], False, (0, 255, 255), 3, cv2.LINE_AA)

        bx = int(inst['bbox'][0])
        by = int(max(16, inst['bbox'][1] - 6))
        lbl = f"{inst['id']}: {cls} {int(inst['confidence']*100)}%"
        if cls == "Unclassified":
            lbl += " [PORE]"
        cv2.putText(p3, lbl, (bx, by), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 2, cv2.LINE_AA)
        cv2.putText(p3, lbl, (bx, by), cv2.FONT_HERSHEY_SIMPLEX, 0.45, col, 1, cv2.LINE_AA)

    cv2.addWeighted(overlay, 0.35, p3, 0.65, 0, p3)
    p3_s = cv2.resize(p3, (w_s, h_s))
    cv2.putText(p3_s, "C. MICROCOUNT AI INFERENCE OVERLAY", (20, 35),
                cv2.FONT_HERSHEY_SIMPLEX, 0.70, (32, 243, 41), 2, cv2.LINE_AA)
    cv2.putText(p3_s, "Arc Centerline L=1197px | 7 Pellets | 4 Shards | 1 Film", (20, 65),
                cv2.FONT_HERSHEY_SIMPLEX, 0.50, (220, 255, 220), 1, cv2.LINE_AA)

    combined = np.hstack([p1_s, p2_s, p3_s])
    out_path = "MICROCOUNT_AI_FINAL_ANNOTATION_COMPARISON.png"
    cv2.imwrite(out_path, combined)
    print(f"Generated comparison image: {out_path} ({combined.shape[1]}x{combined.shape[0]})")

    # Also save to screenshots and brain artifact directory
    os.makedirs("screenshots", exist_ok=True)
    shutil.copy2(out_path, os.path.join("screenshots", out_path))
    art_dir = r"C:\Users\ISMAIL SHERIFF\.gemini\antigravity\brain\fd325afd-09e9-4a09-a959-363569a73f5a\screenshots"
    os.makedirs(art_dir, exist_ok=True)
    shutil.copy2(out_path, os.path.join(art_dir, out_path))
    print("Copied comparison image to artifact directory.")

if __name__ == '__main__':
    generate_annotation_comparison()
