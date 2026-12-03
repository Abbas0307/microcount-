with open('backend/main.py', 'r', encoding='utf-8') as f:
    content = f.read()

target = """        raw_candidates_count = len(candidate_boxes)
        removed_by_nms_count = 0

        for idx, cbox in enumerate(candidate_boxes):
            xyxy = cbox["bbox"]
            cls_id = cbox["class_id"]
            conf = cbox["confidence"]
            c_name = cbox["class_name"]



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

                    continue"""

replacement = """        raw_candidates_count = len(candidate_boxes)
        removed_by_nms_count = 0
        rejected_candidates = []

        for idx, cbox in enumerate(candidate_boxes):
            xyxy = cbox["bbox"]
            cls_id = cbox["class_id"]
            conf = cbox["confidence"]
            c_name = cbox["class_name"]

            bw = max(1.0, xyxy[2] - xyxy[0])
            bh = max(1.0, xyxy[3] - xyxy[1])
            feret_px = float(np.sqrt(bw**2 + bh**2))

            # Filter by exact user operating confidence threshold
            if conf < confidence_threshold:
                removed_by_conf_count += 1
                rejected_candidates.append({
                    "id": f"rej_{idx+1:03d}",
                    "bbox": [round(float(v), 1) for v in xyxy],
                    "confidence": round(float(conf), 3),
                    "class_name": c_name,
                    "reason": "BELOW_CONFIDENCE_THRESHOLD",
                    "details": f"Confidence {conf:.3f} below threshold {confidence_threshold:.2f}"
                })
                continue

            # Exclude whole-image borders (> 60% image area) or sub-pixel noise (< 2.0 px)
            if (bw * bh) > (w * h * 0.60) or feret_px < 2.0:
                removed_by_size_count += 1
                rejected_candidates.append({
                    "id": f"rej_{idx+1:03d}",
                    "bbox": [round(float(v), 1) for v in xyxy],
                    "confidence": round(float(conf), 3),
                    "class_name": c_name,
                    "reason": "SIZE_OUT_OF_BOUNDS",
                    "details": f"Dimensions ({bw:.1f}x{bh:.1f}px) exceed 60% of image area or under 2.0px"
                })
                continue

            # Minimum size thresholding (in um if calibrated, or px if uncalibrated)
            is_cal = (calibration_um_per_px is not None) and (float(calibration_um_per_px) > 0.0)
            if is_cal and min_size_um > 0.0:
                feret_um = feret_px * float(calibration_um_per_px)
                if feret_um < min_size_um:
                    removed_by_size_count += 1
                    rejected_candidates.append({
                        "id": f"rej_{idx+1:03d}",
                        "bbox": [round(float(v), 1) for v in xyxy],
                        "confidence": round(float(conf), 3),
                        "class_name": c_name,
                        "reason": "BELOW_MIN_SIZE_UM",
                        "details": f"Particle size {feret_um:.1f}um below user minimum {min_size_um:.1f}um"
                    })
                    continue"""

content_norm = content.replace('\r\n', '\n')
target_norm = target.replace('\r\n', '\n')
replacement_norm = replacement.replace('\r\n', '\n')

assert target_norm in content_norm, "Target not found in content!"
content_norm = content_norm.replace(target_norm, replacement_norm, 1)

# Also update breakdown dict and return
b_target = """        breakdown = {

            "raw_candidates": raw_candidates_count,"""

b_replacement = """        breakdown = {

            "raw_candidates": raw_candidates_count,
            "rejected_candidates": rejected_candidates,"""

b_target_norm = b_target.replace('\r\n', '\n')
b_replacement_norm = b_replacement.replace('\r\n', '\n')

assert b_target_norm in content_norm, "Breakdown target not found!"
content_norm = content_norm.replace(b_target_norm, b_replacement_norm, 1)

# Also update engine_info in detect_particles
e_target = """                "diagnostic_breakdown": breakdown

            }"""

e_replacement = """                "diagnostic_breakdown": breakdown,
                "rejected_candidates": breakdown.get("rejected_candidates", [])

            }"""

e_target_norm = e_target.replace('\r\n', '\n')
e_replacement_norm = e_replacement.replace('\r\n', '\n')

assert e_target_norm in content_norm, "Engine info target not found!"
content_norm = content_norm.replace(e_target_norm, e_replacement_norm, 1)

# Also update result in analyze_image_endpoint
r_target = """        "diagnostic_breakdown": engine_details.get("diagnostic_breakdown","""

r_replacement = """        "rejected_candidates": engine_details.get("rejected_candidates", []),

        "diagnostic_breakdown": engine_details.get("diagnostic_breakdown","""

r_target_norm = r_target.replace('\r\n', '\n')
r_replacement_norm = r_replacement.replace('\r\n', '\n')

assert r_target_norm in content_norm, "Result target not found!"
content_norm = content_norm.replace(r_target_norm, r_replacement_norm, 1)

with open('backend/main.py', 'w', encoding='utf-8') as f:
    f.write(content_norm)

print("Successfully patched rejected candidates into backend/main.py")
