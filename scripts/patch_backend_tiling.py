with open('backend/main.py', 'r', encoding='utf-8') as f:
    code = f.read()

# 1. Update detect_particles_yolo signature
old_sig = 'def detect_particles_yolo(\n\n        cls,\n\n        image_bgr: np.ndarray,\n\n        confidence_threshold: float = 0.25,\n\n        calibration_um_per_px: float = 1.85,\n\n        model_id: str = "microcount_yolo_trained",\n\n        min_size_um: float = 0.0,\n\n        return_breakdown: bool = False\n\n    ) -> Any:'

new_sig = '''def detect_particles_yolo(
        cls,
        image_bgr: np.ndarray,
        confidence_threshold: float = 0.05,
        calibration_um_per_px: float = 1.85,
        model_id: str = "microcount_yolo_real_v3_robust",
        min_size_um: float = 0.0,
        enable_tiling: bool = True,
        return_breakdown: bool = False
    ) -> Any:'''

# Replace normalized
import re
sig_pattern = r'def detect_particles_yolo\(\s*cls,\s*image_bgr:\s*np\.ndarray,\s*confidence_threshold:\s*float\s*=\s*0\.25,\s*calibration_um_per_px:\s*float\s*=\s*1\.85,\s*model_id:\s*str\s*=\s*"microcount_yolo_trained",\s*min_size_um:\s*float\s*=\s*0\.0,\s*return_breakdown:\s*bool\s*=\s*False\s*\)\s*->\s*Any:'
code = re.sub(sig_pattern, new_sig, code, count=1)

# 2. Find predict block
s1 = '# Predict with baseline threshold (minimum 0.005) and class-agnostic NMS (IoU 0.40)'
s2 = 'c_name = CLASSES[cls_id] if 0 <= cls_id < len(CLASSES) else res.names.get(cls_id, "Fragment")'

idx1 = code.find(s1)
idx2 = code.find(s2, idx1)
assert idx1 != -1 and idx2 != -1, f"predict block indices not found: idx1={idx1}, idx2={idx2}"

new_predict = '''# Adaptive High-Resolution Inference: Sliding-Window Tiling for images > 512px
        base_low_conf = min(0.005, confidence_threshold)
        candidate_boxes = []
        tiling_used = False
        tile_count = 1

        if enable_tiling and (h > 512 or w > 512):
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
                })

        raw_candidates_count = len(candidate_boxes)
        removed_by_nms_count = 0

        for idx, cbox in enumerate(candidate_boxes):
            xyxy = cbox["bbox"]
            cls_id = cbox["class_id"]
            conf = cbox["confidence"]
            c_name = cbox["class_name"]'''

code = code[:idx1] + new_predict + code[idx2 + len(s2):]

# 3. Update detect_particles signature and call
detect_sig_pattern = r'def detect_particles\(\s*cls,\s*image_bgr:\s*np\.ndarray,\s*confidence_threshold:\s*float\s*=\s*0\.25,\s*calibration_um_per_px:\s*float\s*=\s*1\.85,\s*engine:\s*str\s*=\s*"neural_network",\s*model_id:\s*str\s*=\s*"microcount_yolo_trained",\s*min_size_um:\s*float\s*=\s*0\.0\s*\)'

new_detect_sig = '''def detect_particles(
        cls,
        image_bgr: np.ndarray,
        confidence_threshold: float = 0.05,
        calibration_um_per_px: float = 1.85,
        engine: str = "neural_network",
        model_id: str = "microcount_yolo_real_v3_robust",
        min_size_um: float = 0.0,
        enable_tiling: bool = True
    )'''

code = re.sub(detect_sig_pattern, new_detect_sig, code, count=1)

# Pass enable_tiling to detect_particles_yolo inside detect_particles
old_yolo_call = r'particles, breakdown = cls\.detect_particles_yolo\(\s*image_bgr,\s*confidence_threshold=confidence_threshold,\s*calibration_um_per_px=calibration_um_per_px,\s*model_id=model_id,\s*min_size_um=min_size_um,\s*return_breakdown=True\s*\)'

new_yolo_call = '''particles, breakdown = cls.detect_particles_yolo(
                image_bgr,
                confidence_threshold=confidence_threshold,
                calibration_um_per_px=calibration_um_per_px,
                model_id=model_id,
                min_size_um=min_size_um,
                enable_tiling=enable_tiling,
                return_breakdown=True
            )'''

code = re.sub(old_yolo_call, new_yolo_call, code, count=1)

# 4. In analyze_image_endpoint: default confidence_threshold=0.05 and pass enable_tiling
endpoint_sig_pattern = r'confidence_threshold:\s*float\s*=\s*Form\(0\.25\)'
new_endpoint_sig = 'confidence_threshold: float = Form(0.05)'
code = re.sub(endpoint_sig_pattern, new_endpoint_sig, code, count=1)

endpoint_call_pattern = r'particles, engine_details = MicroplasticDetector\.detect_particles\(\s*enhanced_bgr,\s*confidence_threshold=confidence_threshold,\s*calibration_um_per_px=calibration_um_per_px,\s*engine=engine,\s*model_id=model_id or "microcount_yolo_trained",\s*min_size_um=min_size_um\s*\)'

new_endpoint_call = '''particles, engine_details = MicroplasticDetector.detect_particles(
        enhanced_bgr,
        confidence_threshold=confidence_threshold,
        calibration_um_per_px=calibration_um_per_px,
        engine=engine,
        model_id=model_id or "microcount_yolo_real_v3_robust",
        min_size_um=min_size_um,
        enable_tiling=enable_tiling
    )'''

code = re.sub(endpoint_call_pattern, new_endpoint_call, code, count=1)

with open('backend/main.py', 'w', encoding='utf-8') as f:
    f.write(code)

print("backend/main.py updated successfully with sliding-window tiling!")
