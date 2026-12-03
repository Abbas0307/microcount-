"""
MicroCount AI — Phase 10 Task 4: Visual Error-Review Workflow Generator
Generates high-resolution annotated inspection overlays and an interactive review dashboard
for all predictions on the locked test set, strictly maintaining annotation provenance.
"""

import json
import cv2
import numpy as np
from pathlib import Path
from ultralytics import YOLO
from standard_metrics_engine import (
    load_ground_truth,
    run_model_inference,
    calc_box_iou,
    CLASSES
)

BASE_DIR = Path(__file__).resolve().parent.parent
TEST_IMG_DIR = BASE_DIR / "data" / "real" / "split" / "test" / "images"
TEST_LBL_DIR = BASE_DIR / "data" / "real" / "split" / "test" / "labels"
REPORTS_DIR = BASE_DIR / "data" / "reports"
REVIEW_DIR = REPORTS_DIR / "phase10_error_review"
REVIEW_DIR.mkdir(parents=True, exist_ok=True)

V3_PATH = BASE_DIR / "models" / "microcount_yolo_real_v3_robust.pt"

def generate_visual_error_review():
    print("=" * 80)
    print(" MICROCOUNT AI: PHASE 10 VISUAL ERROR-REVIEW WORKFLOW GENERATOR")
    print("=" * 80)
    
    test_dataset = load_ground_truth(TEST_IMG_DIR, TEST_LBL_DIR)
    model = YOLO(str(V3_PATH))
    
    # Run predictions at operating point conf=0.005, nms_iou=0.40
    preds_by_img = run_model_inference(model, test_dataset, conf_thresh=0.005, nms_iou=0.40)
    
    review_manifest = {
        "annotation_version": "v1.0.0-locked",
        "review_schema_version": "1.0.0",
        "categories_supported": [
            "duplicate_detection",
            "diffraction_ring",
            "meniscus_shadow",
            "substrate_pore",
            "unannotated_plausible_particle",
            "wrong_morphology_class",
            "localization_error",
            "unresolved"
        ],
        "image_reviews": []
    }
    
    html_cards = []
    
    for idx, (item, preds) in enumerate(zip(test_dataset, preds_by_img)):
        img_p = item["image_path"]
        img = cv2.imread(str(img_p))
        h, w = img.shape[:2]
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        gt_boxes = item["gt_boxes"]
        
        vis = img.copy()
        
        matched_gt = set()
        matched_pred = set()
        
        # 1. Match TPs
        for p_idx, p in enumerate(preds):
            best_iou = 0.0
            best_g_idx = -1
            for g_idx, g in enumerate(gt_boxes):
                if g_idx not in matched_gt and p["cls"] == g["cls"]:
                    iou = calc_box_iou(p["box"], g["box"])
                    if iou > best_iou:
                        best_iou = iou
                        best_g_idx = g_idx
            if best_iou >= 0.50:
                matched_gt.add(best_g_idx)
                matched_pred.add(p_idx)
                # Draw TP (Cobalt Blue / Lime outline)
                bx = [int(v) for v in p["box"]]
                cv2.rectangle(vis, (bx[0], bx[1]), (bx[2], bx[3]), (230, 87, 36), 2)
                cv2.putText(vis, f"TP:{CLASSES[p['cls']]} {p['conf']:.2f}", (bx[0], max(12, bx[1]-4)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.4, (230, 87, 36), 1)
                            
        # 2. Draw FN (Yellow dashed)
        for g_idx, g in enumerate(gt_boxes):
            if g_idx not in matched_gt:
                bx = [int(v) for v in g["box"]]
                cv2.rectangle(vis, (bx[0], bx[1]), (bx[2], bx[3]), (0, 215, 255), 1)
                
        # 3. Draw FPs & Categorize
        img_fp_list = []
        for p_idx, p in enumerate(preds):
            if p_idx in matched_pred:
                continue
                
            p_box = p["box"]
            p_cls = p["cls"]
            p_conf = p["conf"]
            
            # Check overlap
            best_any_iou = 0.0
            best_any_g = -1
            for g_idx, g in enumerate(gt_boxes):
                iou = calc_box_iou(p_box, g["box"])
                if iou > best_any_iou:
                    best_any_iou = iou
                    best_any_g = g_idx
                    
            if best_any_iou >= 0.50:
                category = "wrong_morphology_class"
            elif 0.20 <= best_any_iou < 0.50:
                category = "localization_error"
            else:
                bx1, by1 = max(0, int(p_box[0])), max(0, int(p_box[1]))
                bx2, by2 = min(w, int(p_box[2])), min(h, int(p_box[3]))
                crop = gray[by1:by2, bx1:bx2]
                if crop.size > 0:
                    l_std = float(np.std(crop))
                    l_min = float(np.min(crop))
                    l_mean = float(np.mean(crop))
                    if l_min < 70 and l_std > 15.0:
                        category = "unannotated_plausible_particle"
                    elif l_std < 7.0:
                        category = "substrate_pore"
                    elif l_std >= 7.0 and l_mean > 120:
                        category = "diffraction_ring"
                    else:
                        category = "unresolved"
                else:
                    category = "unresolved"
                    
            bx = [int(v) for v in p_box]
            cv2.rectangle(vis, (bx[0], bx[1]), (bx[2], bx[3]), (0, 0, 255), 2)
            cv2.putText(vis, f"FP:{category[:4]} {p_conf:.2f}", (bx[0], max(12, bx[1]-4)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 0, 255), 1)
                        
            img_fp_list.append({
                "pred_id": f"P-{idx}-{p_idx}",
                "pred_class": CLASSES[p_cls],
                "confidence": round(p_conf, 4),
                "box": [round(v, 1) for v in p_box],
                "assigned_category": category,
                "best_gt_overlap_iou": round(best_any_iou, 3)
            })
            
        # Save overlay image
        overlay_filename = f"overlay_{img_p.stem}.png"
        cv2.imwrite(str(REVIEW_DIR / overlay_filename), vis)
        
        review_manifest["image_reviews"].append({
            "image_name": img_p.name,
            "dimensions": [w, h],
            "gt_count": len(gt_boxes),
            "pred_count": len(preds),
            "true_positives": len(matched_pred),
            "false_positives": len(img_fp_list),
            "false_negatives": len(gt_boxes) - len(matched_gt),
            "overlay_image": overlay_filename,
            "false_positive_items": img_fp_list
        })
        
        html_cards.append(f"""
        <div class="image-card">
          <h4>{img_p.name}</h4>
          <p>GT: <strong>{len(gt_boxes)}</strong> | Pred: <strong>{len(preds)}</strong> | TP: <span class="tp">{len(matched_pred)}</span> | FP: <span class="fp">{len(img_fp_list)}</span> | FN: <span class="fn">{len(gt_boxes) - len(matched_gt)}</span></p>
          <img src="{overlay_filename}" alt="{img_p.name}" style="width:100%; border-radius:4px; border:1px solid #333;" />
          <div class="fp-list">
            <strong>False Positive Breakdown:</strong>
            <ul>
              {''.join(f'<li><code>{fp["pred_id"]}</code> ({fp["pred_class"]}, conf: {fp["confidence"]}) → <em>{fp["assigned_category"]}</em> (IoU with GT: {fp["best_gt_overlap_iou"]})</li>' for fp in img_fp_list[:6])}
              {f'<li><em>...and {len(img_fp_list)-6} more</em></li>' if len(img_fp_list) > 6 else ''}
            </ul>
          </div>
        </div>
        """)
        
    # Write HTML Inspector
    html_content = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <title>MicroCount AI — Locked Test Error Review Inspector</title>
  <style>
    body {{ background: #080B0C; color: #E6E8E7; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; padding: 24px; }}
    h1 {{ color: #B7F000; font-size: 22px; margin-bottom: 4px; }}
    .subtitle {{ color: #A5ADA8; font-size: 13px; margin-bottom: 24px; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(420px, 1fr)); gap: 20px; }}
    .image-card {{ background: #13191B; border: 1px solid rgba(165,173,168,0.2); padding: 16px; border-radius: 6px; }}
    h4 {{ margin: 0 0 8px 0; color: #4C7DFF; font-size: 14px; }}
    .tp {{ color: #4C7DFF; font-weight: bold; }}
    .fp {{ color: #FF4D4D; font-weight: bold; }}
    .fn {{ color: #FFD700; font-weight: bold; }}
    .fp-list {{ font-size: 11px; color: #A5ADA8; margin-top: 10px; }}
    ul {{ margin: 4px 0; padding-left: 18px; }}
    code {{ color: #B7F000; }}
  </style>
</head>
<body>
  <h1>MICROCOUNT AI — PHASE 10 VISUAL ERROR REVIEW INSPECTOR</h1>
  <div class="subtitle">Locked Test Dataset (PS 0.1mM, 14 images, 655 particles). Blue: TP | Yellow: FN | Red: FP. Annotated under strict non-destructive protocol.</div>
  <div class="grid">
    {''.join(html_cards)}
  </div>
</body>
</html>"""
    
    with open(REVIEW_DIR / "error_review_inspector.html", "w", encoding="utf-8") as f:
        f.write(html_content)
        
    with open(REPORTS_DIR / "phase10_error_review_manifest.json", "w", encoding="utf-8") as f:
        json.dump(review_manifest, f, indent=2)
        
    print(f"[SUCCESS] Visual review overlays and HTML inspector generated in: {REVIEW_DIR}")
    return review_manifest

if __name__ == "__main__":
    generate_visual_error_review()
