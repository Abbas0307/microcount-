with open('backend/measurement.py', 'r', encoding='utf-8') as f:
    text = f.read()

old_block = '''        stats = {
            "total_count": total_count,
            "clean_filter_certified": False,
            "is_calibrated": is_calibrated,
            "measurement_units": "µm" if is_calibrated else "px",
            "calibration_status": f"Calibrated ({calibration_um_per_px} µm/px)" if is_calibrated else "Uncalibrated (Pixel Dimensions Only)",
            "mean_length_px": round(float(np.mean(lengths_px)), 1) if lengths_px else 0.0,
            "median_length_px": round(float(np.median(lengths_px)), 1) if lengths_px else 0.0,
            "mean_length_um": round(float(np.mean(lengths_um)), 2) if (is_calibrated and lengths_um) else None,
            "median_length_um": round(float(np.median(lengths_um)), 2) if (is_calibrated and lengths_um) else None,
            "std_length_um": round(float(np.std(lengths_um)), 2) if (is_calibrated and lengths_um) else None,
            "min_length_um": round(float(np.min(lengths_um)), 2) if (is_calibrated and lengths_um) else None,
            "max_length_um": round(float(np.max(lengths_um)), 2) if (is_calibrated and lengths_um) else None,
            "total_estimated_mass_ug": round(float(np.sum(masses)), 4) if (is_calibrated and masses) else None,
            "particles_per_litre": None,
            "particles_per_litre_status": "Unavailable: Requires filtration volume (L) and filter area",
            "class_counts": class_counts,
            "size_distribution": size_distribution
        }'''

new_block = '''        # Pre-review vs Post-review segregation
        human_confirmed = [p for p in particles if p.get("is_confirmed", False) or p.get("human_status") == "CONFIRMED"]
        human_rejected = [p for p in particles if p.get("human_status") == "REJECTED"]
        unclassified_candidates = [p for p in particles if p.get("classification_status") == "AMBIGUOUS_UNCLASSIFIED"]
        awaiting_review = [p for p in particles if p.get("human_status") in ("UNREVIEWED", "PENDING_REVIEW") and p not in human_confirmed and p not in human_rejected]

        post_review_counts = {"Fibre": 0, "Fragment": 0, "Film": 0, "Pellet": 0}
        for p in human_confirmed:
            c = p.get("confirmed_class") or p.get("class_name", "Fragment")
            if c in post_review_counts:
                post_review_counts[c] += 1

        stats = {
            "total_count": total_count,
            "total_ai_candidates": total_count,
            "candidates_awaiting_review": len(awaiting_review),
            "human_confirmed_count": len(human_confirmed),
            "human_rejected_count": len(human_rejected),
            "unclassified_count": len(unclassified_candidates),
            "clean_filter_certified": False,
            "is_calibrated": is_calibrated,
            "measurement_units": "µm" if is_calibrated else "px",
            "calibration_status": f"Calibrated ({calibration_um_per_px} µm/px)" if is_calibrated else "Uncalibrated (Pixel Dimensions Only)",
            "mean_length_px": round(float(np.mean(lengths_px)), 1) if lengths_px else 0.0,
            "median_length_px": round(float(np.median(lengths_px)), 1) if lengths_px else 0.0,
            "mean_length_um": round(float(np.mean(lengths_um)), 2) if (is_calibrated and lengths_um) else None,
            "median_length_um": round(float(np.median(lengths_um)), 2) if (is_calibrated and lengths_um) else None,
            "std_length_um": round(float(np.std(lengths_um)), 2) if (is_calibrated and lengths_um) else None,
            "min_length_um": round(float(np.min(lengths_um)), 2) if (is_calibrated and lengths_um) else None,
            "max_length_um": round(float(np.max(lengths_um)), 2) if (is_calibrated and lengths_um) else None,
            "total_estimated_mass_ug": round(float(np.sum(masses)), 4) if (is_calibrated and masses) else None,
            "particles_per_litre": None,
            "particles_per_litre_status": "Unavailable: Requires filtration volume (L) and filter area",
            "class_counts": class_counts,
            "pre_review_class_counts": class_counts,
            "post_review_class_counts": post_review_counts,
            "size_distribution": size_distribution
        }'''

text_norm = text.replace('\r\n', '\n')
old_norm = old_block.replace('\r\n', '\n')
new_norm = new_block.replace('\r\n', '\n')

assert old_norm in text_norm, "old_block not found in backend/measurement.py"
text_norm = text_norm.replace(old_norm, new_norm, 1)

with open('backend/measurement.py', 'w', encoding='utf-8', newline='\r\n') as f:
    f.write(text_norm)

print("backend/measurement.py updated successfully!")
