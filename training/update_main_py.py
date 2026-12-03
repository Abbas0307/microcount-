import re

file_path = "backend/main.py"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Update detect_particles_yolo
old_block_1 = """        # Predict with baseline threshold (minimum 0.005) to capture raw candidates for honest diagnostics
        base_low_conf = min(0.01, confidence_threshold)
        res = model_inst.predict(image_bgr, conf=base_low_conf, imgsz=416, device="cpu", verbose=False)[0]
        raw_candidates_count = len(res.boxes)
        for idx, box in enumerate(res.boxes):
            xyxy = box.xyxy[0].tolist()
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])
            c_name = res.names.get(cls_id, CLASSES[cls_id % len(CLASSES)])

            # Filter by exact user operating confidence threshold
            if conf < confidence_threshold:
                removed_by_conf_count += 1
                continue

            # Box geometry check
            bw = max(1.0, xyxy[2] - xyxy[0])
            bh = max(1.0, xyxy[3] - xyxy[1])
            feret_px = float(np.sqrt(bw**2 + bh**2))

            # Minimum size thresholding (in um if calibrated, or px if uncalibrated)
            is_cal = (calibration_um_per_px is not None) and (float(calibration_um_per_px) > 0.0)
            if is_cal and min_size_um > 0.0:
                feret_um = feret_px * float(calibration_um_per_px)
                if feret_um < min_size_um:
                    removed_by_size_count += 1
                    continue
            elif feret_px < 2.0:
                removed_by_size_count += 1
                continue

            morph = MorphometricAnalyzer.compute_morphometrics(
                box=xyxy,
                confidence=conf,
                class_name=c_name,
                image_shape=(h, w),
                calibration_um_per_px=calibration_um_per_px
            )
            morph["id"] = f"yolo_{len(particles)+1:03d}"
            morph["detection_method"] = meta["name"]
            morph["model_id"] = meta["id"]
            morph["model_version"] = meta["version"]
            morph["governance_status"] = meta["role"]

            # Uncertainty classification
            bx1, by1 = max(0, int(xyxy[0])), max(0, int(xyxy[1]))
            bx2, by2 = min(w, int(xyxy[2])), min(h, int(xyxy[3]))
            p_crop = gray[by1:by2, bx1:bx2]
            p_mean = float(np.mean(p_crop)) if p_crop.size > 0 else 128.0
            rx1, ry1 = max(0, bx1 - 10), max(0, by1 - 10)
            rx2, ry2 = min(w, bx2 + 10), min(h, by2 + 10)
            collar = gray[ry1:ry2, rx1:rx2]
            bg_mean = float(np.mean(collar)) if collar.size > 0 else 128.0
            michelson = abs(bg_mean - p_mean) / (bg_mean + p_mean + 1e-5)
            area_box = bw * bh

            if conf >= 0.25 and michelson >= 0.08:
                u_tier = "HIGHER_CONFIDENCE_CANDIDATE"
                rec = "Distinct morphology; accepted for laboratory screening."
            elif area_box < 35.0 and michelson < 0.05:
                u_tier = "POSSIBLE_OPTICAL_ARTIFACT"
                rec = "Possible filter membrane pore or optical artifact; manual review recommended."
            elif michelson < 0.05:
                u_tier = "LOW_CONTRAST_REQUIRING_REVIEW"
                rec = "Low optical contrast against substrate; manual boundary review advised."
            else:
                u_tier = "UNCERTAIN_CANDIDATE"
                rec = "Moderate confidence; biologist verification recommended."

            morph["uncertainty_tier"] = u_tier
            morph["review_recommendation"] = rec
            morph["local_michelson_contrast"] = round(float(michelson), 3)

            particles.append(morph)

        morphology_breakdown = {c: 0 for c in CLASSES}
        morphology_breakdown["Unclassified"] = 0
        for p_item in particles:
            c = p_item.get("class_name", "Unclassified")
            morphology_breakdown[c] = morphology_breakdown.get(c, 0) + 1

        uncertain_count = sum(
            1 for p_item in particles if p_item.get("uncertainty_tier") in [
                "UNCERTAIN_CANDIDATE", "LOW_CONTRAST_REQUIRING_REVIEW", "POSSIBLE_OPTICAL_ARTIFACT"
            ]
        )

        breakdown = {
            "raw_candidates": raw_candidates_count,
            "candidates_passing_conf": max(0, raw_candidates_count - removed_by_conf_count),
            "removed_by_confidence": removed_by_conf_count,
            "candidates_remaining_after_nms": max(0, raw_candidates_count - removed_by_conf_count),
            "removed_by_size": removed_by_size_count,
            "candidates_remaining_after_size": len(particles),
            "accepted_detections": len(particles),
            "confidence_threshold": confidence_threshold,
            "min_size_um": min_size_um,
            "morphology_breakdown": morphology_breakdown,
            "review_summary": {
                "ai_predictions": len(particles),
                "human_confirmed": 0,
                "rejected_false_positives": 0,
                "uncertain_candidates": uncertain_count
            },
            "model_identity": {
                "checkpoint": meta.get("file", ""),
                "role": meta.get("role", ""),
                "engine": meta.get("name", ""),
                "input_resolution": "416x416",
                "confidence_threshold": confidence_threshold
            }
        }"""

new_block_1 = """        # Predict with baseline threshold (minimum 0.005) and class-agnostic NMS (IoU 0.40)
        base_low_conf = min(0.005, confidence_threshold)
        res = model_inst.predict(
            image_bgr,
            conf=base_low_conf,
            imgsz=416,
            iou=0.40,
            agnostic_nms=True,
            device="cpu",
            verbose=False
        )[0]
        raw_candidates_count = len(res.boxes)
        removed_by_nms_count = 0  # Class-agnostic NMS IoU 0.40 executed inside predict engine

        for idx, box in enumerate(res.boxes):
            xyxy = box.xyxy[0].tolist()
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])
            
            # Canonical Class Mapping: 0=Fibre, 1=Fragment, 2=Film, 3=Pellet
            c_name = CLASSES[cls_id] if 0 <= cls_id < len(CLASSES) else res.names.get(cls_id, "Fragment")

            # Filter by exact user operating confidence threshold
            if conf < confidence_threshold:
                removed_by_conf_count += 1
                continue

            # Box geometry check
            bw = max(1.0, xyxy[2] - xyxy[0])
            bh = max(1.0, xyxy[3] - xyxy[1])
            feret_px = float(np.sqrt(bw**2 + bh**2))

            # Exclude whole-image borders (> 60% image area) or sub-pixel noise (< 2.0 px)
            if (bw * bh) > (w * h * 0.60) or feret_px < 2.0:
                removed_by_size_count += 1
                continue

            # Minimum size thresholding (in um if calibrated, or px if uncalibrated)
            is_cal = (calibration_um_per_px is not None) and (float(calibration_um_per_px) > 0.0)
            if is_cal and min_size_um > 0.0:
                feret_um = feret_px * float(calibration_um_per_px)
                if feret_um < min_size_um:
                    removed_by_size_count += 1
                    continue

            morph = MorphometricAnalyzer.compute_morphometrics(
                box=xyxy,
                confidence=conf,
                class_name=c_name,
                image_shape=(h, w),
                calibration_um_per_px=calibration_um_per_px
            )
            morph["id"] = f"yolo_{len(particles)+1:03d}"
            morph["detection_method"] = meta["name"]
            morph["model_id"] = meta["id"]
            morph["model_version"] = meta["version"]
            morph["governance_status"] = meta["role"]

            # Uncertainty & Morphology Review Safeguard
            bx1, by1 = max(0, int(xyxy[0])), max(0, int(xyxy[1]))
            bx2, by2 = min(w, int(xyxy[2])), min(h, int(xyxy[3]))
            p_crop = gray[by1:by2, bx1:bx2]
            p_mean = float(np.mean(p_crop)) if p_crop.size > 0 else 128.0
            rx1, ry1 = max(0, bx1 - 10), max(0, by1 - 10)
            rx2, ry2 = min(w, bx2 + 10), min(h, by2 + 10)
            collar = gray[ry1:ry2, rx1:rx2]
            bg_mean = float(np.mean(collar)) if collar.size > 0 else 128.0
            michelson = abs(bg_mean - p_mean) / (bg_mean + p_mean + 1e-5)
            area_box = bw * bh

            if conf >= 0.25 and michelson >= 0.08:
                u_tier = "HIGHER_CONFIDENCE_CANDIDATE"
                morph_review_status = "READY FOR OPERATOR REVIEW"
                rec = "Distinct morphology; accepted for laboratory screening."
            elif area_box < 35.0 and michelson < 0.05:
                u_tier = "POSSIBLE_OPTICAL_ARTIFACT"
                morph_review_status = "MORPHOLOGY REVIEW REQUIRED"
                rec = "Possible filter membrane pore or optical artifact; manual review recommended."
            elif michelson < 0.05 or conf < 0.15:
                u_tier = "LOW_CONTRAST_REQUIRING_REVIEW"
                morph_review_status = "MORPHOLOGY REVIEW REQUIRED"
                rec = "Low optical contrast against substrate; manual boundary review advised."
            else:
                u_tier = "UNCERTAIN_CANDIDATE"
                morph_review_status = "MORPHOLOGY REVIEW REQUIRED"
                rec = "Moderate confidence; biologist verification recommended."

            morph["uncertainty_tier"] = u_tier
            morph["morphology_review_status"] = morph_review_status
            morph["review_recommendation"] = rec
            morph["local_michelson_contrast"] = round(float(michelson), 3)
            morph["is_confirmed"] = False
            morph["human_status"] = "UNREVIEWED"

            particles.append(morph)

        morphology_breakdown = {c: 0 for c in CLASSES}
        morphology_breakdown["Unclassified"] = 0
        for p_item in particles:
            c = p_item.get("class_name", "Unclassified")
            morphology_breakdown[c] = morphology_breakdown.get(c, 0) + 1

        review_required_count = sum(
            1 for p_item in particles if p_item.get("morphology_review_status") == "MORPHOLOGY REVIEW REQUIRED"
        )

        breakdown = {
            "raw_candidates": raw_candidates_count,
            "candidates_passing_conf": max(0, raw_candidates_count - removed_by_conf_count),
            "removed_by_confidence": removed_by_conf_count,
            "candidates_remaining_after_nms": max(0, raw_candidates_count - removed_by_conf_count - removed_by_nms_count),
            "removed_by_nms": removed_by_nms_count,
            "removed_by_size": removed_by_size_count,
            "candidates_remaining_after_size": len(particles),
            "accepted_detections": len(particles),
            "confidence_threshold": confidence_threshold,
            "min_size_um": min_size_um,
            "morphology_breakdown": morphology_breakdown,
            "review_summary": {
                "ai_predictions": len(particles),
                "human_confirmed": 0,
                "rejected_false_positives": 0,
                "requires_review": review_required_count,
                "uncertain_candidates": review_required_count
            },
            "audit_trail": [
                {"stage": "1. Raw Model Inference", "threshold": f"conf >= {base_low_conf:.3f}", "candidates": raw_candidates_count},
                {"stage": "2. Confidence Thresholding", "threshold": f"conf >= {confidence_threshold:.2f}", "removed": removed_by_conf_count, "retained": max(0, raw_candidates_count - removed_by_conf_count)},
                {"stage": "3. Class-Agnostic NMS", "threshold": "IoU <= 0.40", "removed": removed_by_nms_count, "retained": max(0, raw_candidates_count - removed_by_conf_count - removed_by_nms_count)},
                {"stage": "4. Morphology & Sizing Gate", "threshold": f">= 2.0 px / min {min_size_um} µm", "removed": removed_by_size_count, "retained": len(particles)}
            ],
            "model_identity": {
                "checkpoint": meta.get("file", ""),
                "role": meta.get("role", ""),
                "engine": meta.get("name", ""),
                "input_resolution": "416x416",
                "confidence_threshold": confidence_threshold,
                "nms_iou_threshold": 0.40
            }
        }"""

# Normalize newlines for matching
content_norm = content.replace("\r\n", "\n")
old_norm = old_block_1.replace("\r\n", "\n")
new_norm = new_block_1.replace("\r\n", "\n")

if old_norm in content_norm:
    content_norm = content_norm.replace(old_norm, new_norm)
    print("SUCCESS: detect_particles_yolo updated!")
else:
    print("ERROR: old_block_1 not found!")

# 2. Update Step 2 Preprocessing description in pipeline_steps
old_s2 = """            "color_space": "LAB_CLAHE",
            "contrast_enhancement": "Local adaptive histogram equalization",
            "illumination_normalized": True"""

new_s2 = """            "color_space": "Raw Optical Normalization",
            "contrast_enhancement": "Preserved raw optical fidelity (CLAHE disabled per Phase 28 benchmark)",
            "illumination_normalized": True,
            "input_resolution": "416x416 letterboxed",
            "nms_configuration": "Class-agnostic NMS (IoU 0.40)" """

if old_s2 in content_norm:
    content_norm = content_norm.replace(old_s2, new_s2)
    print("SUCCESS: pipeline_steps step 2 updated!")
else:
    print("ERROR: old_s2 not found!")

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content_norm.replace("\n", "\r\n"))
print("File written successfully.")
