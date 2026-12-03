import re

with open('backend/main.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Define helper method before detect_particles_yolo
helper_code = '''    @classmethod
    def _extract_candidates_with_scores(
        cls,
        model_inst: Any,
        img_bgr: np.ndarray,
        base_low_conf: float = 0.005,
        iou_threshold: float = 0.40
    ) -> List[Dict[str, Any]]:
        """
        Extracts bounding box proposals along with complete 4-class morphology scores.
        Falls back safely to standard predict if tensor extraction is unavailable.
        """
        h, w = img_bgr.shape[:2]
        candidate_boxes = []

        try:
            from ultralytics.utils import nms
            import torch

            gain = min(416.0 / h, 416.0 / w)
            pad_w = (416.0 - w * gain) / 2.0
            pad_h = (416.0 - h * gain) / 2.0

            resized = cv2.resize(img_bgr, (int(round(w * gain)), int(round(h * gain))))
            canvas = np.full((416, 416, 3), 114, dtype=np.uint8)
            r_h, r_w = resized.shape[:2]
            top_p = int(round(pad_h))
            left_p = int(round(pad_w))
            canvas[top_p:top_p + r_h, left_p:left_p + r_w] = resized

            blob = canvas[:, :, ::-1].transpose(2, 0, 1).astype(np.float32) / 255.0
            blob_t = torch.from_numpy(np.expand_dims(blob, 0))

            if hasattr(model_inst, 'run'):
                raw = model_inst.run([model_inst.get_outputs()[0].name], {model_inst.get_inputs()[0].name: blob})[0]
                raw_t = torch.from_numpy(raw)
            else:
                with torch.no_grad():
                    raw_t = model_inst.model(blob_t)
                    if isinstance(raw_t, (list, tuple)):
                        raw_t = raw_t[0]

            kept, idxs = nms.non_max_suppression(
                raw_t,
                conf_thres=base_low_conf,
                iou_thres=iou_threshold,
                agnostic=True,
                return_idxs=True
            )

            if len(kept) > 0 and len(kept[0]) > 0:
                kept_boxes = kept[0]
                anchor_indices = idxs[0]

                for i in range(len(kept_boxes)):
                    b = kept_boxes[i]
                    anchor_idx = anchor_indices[i]
                    raw_scores = raw_t[0, 4:, anchor_idx].cpu().numpy()

                    bx1 = max(0.0, min(float(w), (float(b[0]) - pad_w) / gain))
                    by1 = max(0.0, min(float(h), (float(b[1]) - pad_h) / gain))
                    bx2 = max(0.0, min(float(w), (float(b[2]) - pad_w) / gain))
                    by2 = max(0.0, min(float(h), (float(b[3]) - pad_h) / gain))

                    conf = float(b[4])
                    cid = int(b[5])

                    c_scores = {
                        CLASSES[j]: round(float(raw_scores[j]), 4)
                        for j in range(min(len(CLASSES), len(raw_scores)))
                    }
                    sorted_scores = sorted(c_scores.items(), key=lambda kv: kv[1], reverse=True)
                    top_cls, top_sc = sorted_scores[0]
                    second_cls, second_sc = sorted_scores[1] if len(sorted_scores) > 1 else ("None", 0.0)
                    score_margin = round(top_sc - second_sc, 4)

                    # Ambiguity threshold: low absolute confidence or narrow margin
                    is_ambiguous = (top_sc < 0.15) or (score_margin < 0.05)

                    candidate_boxes.append({
                        "bbox": [round(bx1, 1), round(by1, 1), round(bx2, 1), round(by2, 1)],
                        "confidence": round(conf, 3),
                        "class_id": cid,
                        "class_name": CLASSES[cid] if 0 <= cid < len(CLASSES) else "Fragment",
                        "class_scores": c_scores,
                        "top_class": top_cls,
                        "top_score": top_sc,
                        "second_class": second_cls,
                        "second_score": second_sc,
                        "score_margin": score_margin,
                        "classification_status": "AMBIGUOUS_UNCLASSIFIED" if is_ambiguous else "AI_PREDICTED",
                        "classification_label": "UNCLASSIFIED — HUMAN REVIEW REQUIRED" if is_ambiguous else top_cls
                    })
                return candidate_boxes
        except Exception:
            pass

        # Fallback using standard predict
        res = model_inst.predict(
            img_bgr,
            conf=base_low_conf,
            imgsz=416,
            iou=iou_threshold,
            agnostic_nms=True,
            device="cpu",
            verbose=False
        )[0]
        for b in res.boxes:
            b_xyxy = b.xyxy[0].tolist()
            cid = int(b.cls[0])
            cname = CLASSES[cid] if 0 <= cid < len(CLASSES) else res.names.get(cid, "Fragment")
            candidate_boxes.append({
                "bbox": [round(float(v), 1) for v in b_xyxy],
                "confidence": round(float(b.conf[0]), 3),
                "class_id": cid,
                "class_name": cname,
                "class_scores": {cname: round(float(b.conf[0]), 3)},
                "top_class": cname,
                "top_score": round(float(b.conf[0]), 3),
                "second_class": "None",
                "second_score": 0.0,
                "score_margin": round(float(b.conf[0]), 3),
                "classification_status": "AI_PREDICTED",
                "classification_label": cname
            })
        return candidate_boxes

    @classmethod
    def detect_particles_yolo('''

content = content.replace('    @classmethod\n    def detect_particles_yolo(', helper_code, 1)

# 2. Replace the candidate_boxes assignment in detect_particles_yolo
old_infer_block = '''        if enable_tiling and (h > 512 or w > 512):
            tiler = SlidingWindowTiler(tile_size=416, overlap=0.20)
            tiles = tiler.generate_tiles(image_bgr)
            tile_count = len(tiles)
            tiling_used = True

            def tile_infer_fn(tile_img):
                r = model_inst.predict(
                    tile_img,
                    conf=base_low_conf,
                    imgsz=416,
                    iou=0.40,
                    agnostic_nms=True,
                    device="cpu",
                    verbose=False
                )[0]
                t_dets = []
                for b in r.boxes:
                    b_xyxy = b.xyxy[0].tolist()
                    cid = int(b.cls[0])
                    cname = CLASSES[cid] if 0 <= cid < len(CLASSES) else r.names.get(cid, "Fragment")
                    t_dets.append({
                        "bbox": b_xyxy,
                        "confidence": float(b.conf[0]),
                        "class_id": cid,
                        "class_name": cname
                    })
                return t_dets

            candidate_boxes = tiler.process_tiled_inference(image_bgr, tile_infer_fn, iou_threshold=0.40)
        else:
            res = model_inst.predict(
                image_bgr,
                conf=base_low_conf,
                imgsz=416,
                iou=0.40,
                agnostic_nms=True,
                device="cpu",
                verbose=False
            )[0]
            for b in res.boxes:
                b_xyxy = b.xyxy[0].tolist()
                cid = int(b.cls[0])
                cname = CLASSES[cid] if 0 <= cid < len(CLASSES) else res.names.get(cid, "Fragment")
                candidate_boxes.append({
                    "bbox": b_xyxy,
                    "confidence": float(b.conf[0]),
                    "class_id": cid,
                    "class_name": cname
                })'''

new_infer_block = '''        if enable_tiling and (h > 512 or w > 512):
            tiler = SlidingWindowTiler(tile_size=416, overlap=0.20)
            tiles = tiler.generate_tiles(image_bgr)
            tile_count = len(tiles)
            tiling_used = True

            def tile_infer_fn(tile_img):
                return cls._extract_candidates_with_scores(model_inst, tile_img, base_low_conf, iou_threshold=0.40)

            candidate_boxes = tiler.process_tiled_inference(image_bgr, tile_infer_fn, iou_threshold=0.40)
        else:
            candidate_boxes = cls._extract_candidates_with_scores(model_inst, image_bgr, base_low_conf, iou_threshold=0.40)'''

# Normalize line endings
content_norm = content.replace('\r\n', '\n')
old_infer_norm = old_infer_block.replace('\r\n', '\n')
new_infer_norm = new_infer_block.replace('\r\n', '\n')

assert old_infer_norm in content_norm, "old_infer_block not found!"
content_norm = content_norm.replace(old_infer_norm, new_infer_norm, 1)

# 3. Add class_scores and ambiguity fields to morph in particles loop
old_morph_init = '''            morph["id"] = f"yolo_{len(particles)+1:03d}"'''
new_morph_init = '''            morph["id"] = f"yolo_{len(particles)+1:03d}"
            morph["class_scores"] = cbox.get("class_scores", {c_name: conf})
            morph["top_class"] = cbox.get("top_class", c_name)
            morph["top_score"] = cbox.get("top_score", conf)
            morph["second_class"] = cbox.get("second_class", "None")
            morph["second_score"] = cbox.get("second_score", 0.0)
            morph["score_margin"] = cbox.get("score_margin", 0.0)
            morph["classification_status"] = cbox.get("classification_status", "AI_PREDICTED")
            morph["classification_label"] = cbox.get("classification_label", c_name)'''

old_morph_norm = old_morph_init.replace('\r\n', '\n')
new_morph_norm = new_morph_init.replace('\r\n', '\n')
assert old_morph_norm in content_norm, "old_morph_init not found!"
content_norm = content_norm.replace(old_morph_norm, new_morph_norm, 1)

# Write back
with open('backend/main.py', 'w', encoding='utf-8', newline='\r\n') as f:
    f.write(content_norm)

print("backend/main.py patched successfully!")
