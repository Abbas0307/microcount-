import cv2, torch, numpy as np
from ultralytics import YOLO
from ultralytics.utils import nms

def extract_yolo_predictions_with_scores(model_inst, image_bgr, conf_thresh=0.05, iou_thresh=0.40):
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
    
    # If ONNX session:
    if hasattr(model_inst, 'run'):
        raw = model_inst.run([model_inst.get_outputs()[0].name], {model_inst.get_inputs()[0].name: blob})[0]
        raw_t = torch.from_numpy(raw)
    else: # PyTorch model
        with torch.no_grad():
            raw_t = model_inst.model(blob_t)
            if isinstance(raw_t, (list, tuple)):
                raw_t = raw_t[0]
                
    # Run NMS with return_idxs=True
    base_low = min(0.005, conf_thresh)
    kept, idxs = nms.non_max_suppression(
        raw_t,
        conf_thres=base_low,
        iou_thres=iou_thresh,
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
        raw_scores = raw_t[0, 4:, anchor_idx].cpu().numpy() # [4]
        
        # Scale back to original coordinates
        bx1 = max(0.0, min(float(w), (float(b[0]) - pad_w) / gain))
        by1 = max(0.0, min(float(h), (float(b[1]) - pad_h) / gain))
        bx2 = max(0.0, min(float(w), (float(b[2]) - pad_w) / gain))
        by2 = max(0.0, min(float(h), (float(b[3]) - pad_h) / gain))
        
        conf = float(b[4])
        cid = int(b[5])
        
        # Class scores dictionary
        c_scores = {
            CLASSES[j]: round(float(raw_scores[j]), 4)
            for j in range(min(len(CLASSES), len(raw_scores)))
        }
        sorted_scores = sorted(c_scores.items(), key=lambda kv: kv[1], reverse=True)
        top_cls, top_sc = sorted_scores[0]
        second_cls, second_sc = sorted_scores[1]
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

if __name__ == '__main__':
    img_path = 'data/real/split/train/images/REAL_PS_SDS_0.01mM_PS_3.1_10_7_21.png'
    img = cv2.imread(img_path)
    m = YOLO('models/microcount_yolo_real_v3_robust.pt')
    dets = extract_yolo_predictions_with_scores(m, img, conf_thresh=0.05)
    print(f"Total raw candidates extracted: {len(dets)}")
    accepted = [d for d in dets if d['confidence'] >= 0.05]
    print(f"Accepted candidates (conf >= 0.05): {len(accepted)}")
    
    ambig_count = sum(1 for d in accepted if d['classification_status'] == 'AMBIGUOUS_UNCLASSIFIED')
    print(f"Ambiguous / Unclassified: {ambig_count} / {len(accepted)}")
    
    print("\nSample accepted candidates with full scores:")
    for d in accepted[:5]:
        print(f"  {d['class_name']} ({d['confidence']*100:.1f}%) | Top: {d['top_class']} ({d['top_score']*100:.1f}%) | 2nd: {d['second_class']} ({d['second_score']*100:.1f}%) | Margin: {d['score_margin']*100:.1f}% | Status: {d['classification_status']}")
