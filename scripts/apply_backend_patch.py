import sys

patch_code = '''    @classmethod
    def _extract_candidates_with_scores(cls, model_inst, image_bgr: np.ndarray, conf_thresh: float = 0.05, iou_threshold: float = 0.40) -> List[Dict[str, Any]]:
        import torch
        from ultralytics.utils import nms
        CLASSES = ["Fibre", "Fragment", "Film", "Pellet"]
        h, w = image_bgr.shape[:2]
        
        # Preprocess matching YOLO standard letterbox 416x416
        gain = min(416.0 / h, 416.0 / w)
        pad_w = (416.0 - w * gain) / 2.0
        pad_h = (416.0 - h * gain) / 2.0
        
        resized = cv2.resize(image_bgr, (int(round(w * gain)), int(round(h * gain))))
        canvas = np.full((416, 416, 3), 114, dtype=np.uint8)
        r_h, r_w = resized.shape[:2]
        top_p = int(round(pad_h))
        left_p = int(round(pad_w))
        canvas[top_p:top_p + r_h, left_p:left_p + r_w] = resized
        
        blob = canvas[:, :, ::-1].transpose(2, 0, 1).astype(np.float32) / 255.0
        blob = np.expand_dims(blob, 0)
        blob_t = torch.from_numpy(blob)
        
        # If ONNX session
        if hasattr(model_inst, 'run'):
            raw = model_inst.run([model_inst.get_outputs()[0].name], {model_inst.get_inputs()[0].name: blob})[0]
            raw_t = torch.from_numpy(raw)
        else: # PyTorch Ultralytics YOLO model
            with torch.no_grad():
                dev = next(model_inst.model.parameters()).device
                blob_t = blob_t.to(dev)
                raw_t = model_inst.model(blob_t)
                if isinstance(raw_t, (list, tuple)):
                    raw_t = raw_t[0]
                    
        base_low = min(0.005, conf_thresh)
        kept, idxs = nms.non_max_suppression(
            raw_t,
            conf_thres=base_low,
            iou_thres=iou_threshold,
            agnostic=True,
            return_idxs=True
        )
        
        results = []
        if len(kept) == 0 or len(kept[0]) == 0:
            return results
            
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
            
            # Ambiguity threshold: if top score is < 0.15 or margin between top-1 and top-2 is < 0.05
            is_ambiguous = (top_sc < 0.15) or (score_margin < 0.05)
            
            results.append({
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
                "classification_label": "UNCLASSIFIED — HUMAN REVIEW REQUIRED" if is_ambiguous else top_cls,
                "human_status": "PENDING_REVIEW"
            })
            
        return results

'''

with open("backend/main.py", "r", encoding="utf-8") as f:
    content = f.read()

target = 'class MicroplasticDetector:\n\n    """Manages independent deep-learning inference and OpenCV morphological baseline."""\n\n\n\n    @classmethod'

if target in content:
    replacement = 'class MicroplasticDetector:\n\n    """Manages independent deep-learning inference and OpenCV morphological baseline."""\n\n' + patch_code + '\n    @classmethod'
    content = content.replace(target, replacement, 1)
    with open("backend/main.py", "w", encoding="utf-8") as f:
        f.write(content)
    print("SUCCESS: Patched backend/main.py with _extract_candidates_with_scores")
else:
    print("ERROR: Target string not found in backend/main.py")
    sys.exit(1)
