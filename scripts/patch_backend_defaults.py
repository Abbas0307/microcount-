import os

path = "backend/main.py"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Update backend defaults
old_sig = 'model_id: Optional[str] = Form("microcount_yolo_real_v3_robust")'
new_sig = 'model_id: Optional[str] = Form("microcount_yolo_exp_segmentation")'
if old_sig in content:
    content = content.replace(old_sig, new_sig, 1)
    print("Replaced old_sig")

old_def2 = 'model_id=model_id or "microcount_yolo_real_v3_robust"'
new_def2 = 'model_id=model_id or "microcount_yolo_exp_segmentation"'
if old_def2 in content:
    content = content.replace(old_def2, new_def2, 1)
    print("Replaced old_def2")

old_def3 = 'model_id: str = "microcount_yolo_real_v3_robust",'
new_def3 = 'model_id: str = "microcount_yolo_exp_segmentation",'
if old_def3 in content:
    content = content.replace(old_def3, new_def3, 1)
    print("Replaced old_def3")

# 2. Add top-level metric fields in detect_particles_yolo
old_morph_id = 'morph["id"] = f"yolo_{len(particles)+1:03d}"'
new_morph_id = '''morph["id"] = f"yolo_{len(particles)+1:03d}"
            px_info = morph.get("pixels", {})
            morph["mask_area_px"] = px_info.get("area_px", bw * bh)
            morph["perimeter_px"] = px_info.get("perimeter_px", 2 * (bw + bh))
            morph["circularity"] = px_info.get("circularity", 0.0)
            morph["aspect_ratio"] = px_info.get("aspect_ratio", round(feret_px / max(1.0, min(bw, bh)), 2))
            morph["feret_length_px"] = px_info.get("feret_length_px", round(feret_px, 1))
            morph["feret_width_px"] = px_info.get("feret_width_px", round(min(bw, bh), 1))'''

if old_morph_id in content and 'morph["mask_area_px"]' not in content:
    content = content.replace(old_morph_id, new_morph_id, 1)
    print("Replaced old_morph_id")

with open(path, "w", encoding="utf-8") as f:
    f.write(content)

print("Done patching backend/main.py")
