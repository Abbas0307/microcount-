import os, sys, cv2, json, torch, numpy as np
from ultralytics import YOLO

specimen_img = "data/real_with_hard_negatives/train/images/REAL_PS_SDS_0.01mM_PS_3.1_10_7_21.png"
specimen_lbl = "data/real_with_hard_negatives/train/labels/REAL_PS_SDS_0.01mM_PS_3.1_10_7_21.txt"

if not os.path.exists(specimen_img):
    # Try search across entire repo
    import glob
    matches = glob.glob(f"**/*REAL_PS_SDS_0.01mM_PS_3.1_10_7_21.png", recursive=True)
    if matches:
        specimen_img = matches[0]
        specimen_lbl = specimen_img.replace("images", "labels").rsplit(".", 1)[0] + ".txt"

print(f"Specimen Image: {specimen_img}")
print(f"Specimen Labels: {specimen_lbl}")

img = cv2.imread(specimen_img)
h, w, c = img.shape
print(f"Image Resolution: {w}x{h} px, Channels: {c}")

# Read ground truth
gt_boxes = []
class_names = ["Fibre", "Fragment", "Film", "Pellet"]
if os.path.exists(specimen_lbl):
    with open(specimen_lbl) as f:
        for l in f:
            parts = l.strip().split()
            if parts:
                cid, cx, cy, bw, bh = int(parts[0]), float(parts[1])*w, float(parts[2])*h, float(parts[3])*w, float(parts[4])*h
                gt_boxes.append({
                    "class_id": cid,
                    "class_name": class_names[cid] if cid < len(class_names) else f"Class_{cid}",
                    "bbox": [cx - bw/2, cy - bh/2, cx + bw/2, cy + bh/2],
                    "width": bw,
                    "height": bh,
                    "area": bw * bh
                })
print(f"Total Ground-Truth Objects: {len(gt_boxes)}")
gt_counts = {}
for g in gt_boxes:
    gt_counts[g["class_name"]] = gt_counts.get(g["class_name"], 0) + 1
print(f"Ground-Truth Breakdown: {gt_counts}")

# Run Candidate v3 with low confidence (0.005) to capture raw proposals
model_path = "models/microcount_yolo_real_v3_robust.pt"
m = YOLO(model_path)
results_raw = m.predict(specimen_img, conf=0.005, iou=0.40, imgsz=416, verbose=False)[0]

raw_boxes = []
for b in results_raw.boxes:
    xyxy = b.xyxy[0].cpu().numpy()
    conf = float(b.conf[0])
    cid = int(b.cls[0])
    raw_boxes.append({
        "class_id": cid,
        "class_name": class_names[cid],
        "bbox": [round(float(v), 1) for v in xyxy],
        "conf": round(conf, 3),
        "w": round(float(xyxy[2] - xyxy[0]), 1),
        "h": round(float(xyxy[3] - xyxy[1]), 1)
    })

print(f"Raw Proposals (conf >= 0.005): {len(raw_boxes)}")

# Filter at operational threshold (conf >= 0.05)
accepted = []
rejected = []
for r in raw_boxes:
    bw, bh = r["w"], r["h"]
    feret = np.sqrt(bw**2 + bh**2)
    if r["conf"] < 0.05:
        rejected.append({**r, "reason": "BELOW_CONFIDENCE_THRESHOLD"})
    elif (bw * bh) > (w * h * 0.60) or feret < 2.0:
        rejected.append({**r, "reason": "SIZE_OUT_OF_BOUNDS"})
    else:
        accepted.append(r)

print(f"Accepted Detections (conf >= 0.05): {len(accepted)}")
print(f"Rejected Proposals: {len(rejected)}")

acc_counts = {}
for a in accepted:
    acc_counts[a["class_name"]] = acc_counts.get(a["class_name"], 0) + 1
print(f"Accepted Breakdown: {acc_counts}")

rej_reasons = {}
for r in rejected:
    rej_reasons[r["reason"]] = rej_reasons.get(r["reason"], 0) + 1
print(f"Rejection Reasons: {rej_reasons}")

# Save detailed evidence JSON for inclusion in reports
evidence = {
    "specimen": os.path.basename(specimen_img),
    "resolution": f"{w}x{h}",
    "gt_total": len(gt_boxes),
    "gt_breakdown": gt_counts,
    "raw_proposals_count": len(raw_boxes),
    "accepted_count": len(accepted),
    "accepted_breakdown": acc_counts,
    "rejected_count": len(rejected),
    "rejection_reasons": rej_reasons,
    "accepted_detections": accepted,
    "rejected_detections": rejected[:15] # first 15 for brevity
}

with open("scripts/specimen_reproduction_evidence.json", "w") as fp:
    json.dump(evidence, fp, indent=2)

print("Evidence saved to scripts/specimen_reproduction_evidence.json")
