#!/usr/bin/env python3
"""
MicroCount AI - Morphometric Measurement & Sizing Engine
Calculates Feret dimensions (max length, min width), area, aspect ratio,
circularity, physical calibration (microns), and size-fraction distributions.
"""

import math
import numpy as np
import cv2
from typing import List, Dict, Any, Optional

class MorphometricAnalyzer:
    """Scientific measurement engine for microplastic particles."""

    # Standard ISO/NOAA microplastic size brackets in microns
    SIZE_BRACKETS = {
        "1_100um": (1.0, 100.0, "1 - 100 µm (Fine Microplastics)"),
        "100_300um": (100.0, 300.0, "100 - 300 µm (Small Microplastics)"),
        "300_1000um": (300.0, 1000.0, "300 - 1000 µm (Medium Microplastics)"),
        "1000_5000um": (1000.0, 5000.0, "1000 - 5000 µm (Coarse Microplastics)"),
        "gt5000um": (5000.0, 1e9, "> 5000 µm (Mesoplastic Fraction)")
    }

    # Mean density of common waterborne polymers (PE, PP, PET, PS, Nylon) in g/cm³
    MEAN_POLYMER_DENSITY_G_CM3 = 1.05

    @classmethod
    def compute_morphometrics(
        cls,
        box: List[float], # [x1, y1, x2, y2]
        confidence: float,
        class_name: str,
        image_shape: tuple,
        calibration_um_per_px: float = 1.85,
        mask_contour: Optional[np.ndarray] = None
    ) -> Dict[str, Any]:
        """
        Computes geometric and physical particle parameters.
        """
        x1, y1, x2, y2 = box
        bw = max(1.0, x2 - x1)
        bh = max(1.0, y2 - y1)

        # Standard bounding box coordinates
        cx = float(x1 + bw / 2.0)
        cy = float(y1 + bh / 2.0)

        # Rotate rect / Feret measurements
        if mask_contour is not None and len(mask_contour) >= 5:
            # High-fidelity contour based metrics
            rect = cv2.minAreaRect(mask_contour)
            (rcx, rcy), (rw, rh), angle = rect
            feret_length_px = max(rw, rh)
            feret_width_px = max(1.0, min(rw, rh))
            area_px = float(cv2.contourArea(mask_contour))
            perimeter_px = float(cv2.arcLength(mask_contour, True))
        else:
            # Box-based Feret estimation
            feret_length_px = max(bw, bh)
            feret_width_px = max(1.0, min(bw, bh))
            angle = 0.0
            area_px = float(bw * bh * (math.pi / 4.0)) # Elliptical approximation factor
            # Ramanujan's first approximation for ellipse perimeter: p ≈ π [ 3(a+b) - sqrt((3a+b)(a+3b)) ]
            semi_a = bw / 2.0
            semi_b = bh / 2.0
            perimeter_px = float(max(1.0, math.pi * (3.0 * (semi_a + semi_b) - math.sqrt((3.0 * semi_a + semi_b) * (semi_a + 3.0 * semi_b)))))

        aspect_ratio = float(feret_length_px / max(0.1, feret_width_px))
        circularity = float(min(1.0, (4 * math.pi * area_px) / max(1.0, perimeter_px ** 2)))

        # Physical units conversion & Scientific Safeguards
        # If calibration is missing (<= 0 or None), strictly report pixel metrics and suppress µm/mass
        is_calibrated = (calibration_um_per_px is not None) and (float(calibration_um_per_px) > 0.0)
        cal = float(calibration_um_per_px) if is_calibrated else None

        if is_calibrated:
            length_um = float(feret_length_px * cal)
            width_um = float(feret_width_px * cal)
            area_um2 = float(area_px * (cal ** 2))
            esd_um = float(2.0 * math.sqrt(max(0.1, area_um2 / math.pi))) # Equivalent spherical diameter

            # Estimate volume (µm³) and mass (µg) assuming prolate ellipsoid
            # V = 4/3 * pi * (length/2) * (width/2)^2
            vol_um3 = float((4.0 / 3.0) * math.pi * (length_um / 2.0) * ((width_um / 2.0) ** 2))
            vol_cm3 = vol_um3 * 1e-12
            mass_ug = float(vol_cm3 * cls.MEAN_POLYMER_DENSITY_G_CM3 * 1e6)

            # Determine size bracket
            size_bracket = "1_100um"
            size_label = "1 - 100 µm"
            for key, (b_min, b_max, label) in cls.SIZE_BRACKETS.items():
                if b_min <= length_um < b_max:
                    size_bracket = key
                    size_label = label
                    break
        else:
            length_um = None
            width_um = None
            area_um2 = None
            esd_um = None
            vol_um3 = None
            mass_ug = None
            size_bracket = "uncalibrated"
            size_label = "Uncalibrated (Pixel Dimensions Only)"

        return {
            "bbox": [round(float(x), 1) for x in box],
            "center": [round(cx, 1), round(cy, 1)],
            "class_name": class_name,
            "confidence": round(float(confidence), 3),
            "is_calibrated": is_calibrated,
            "units": "µm" if is_calibrated else "px",
            "pixels": {
                "feret_length_px": round(feret_length_px, 1),
                "feret_width_px": round(feret_width_px, 1),
                "area_px": round(area_px, 1),
                "perimeter_px": round(perimeter_px, 1),
                "aspect_ratio": round(aspect_ratio, 2),
                "circularity": round(circularity, 3),
                "orientation_deg": round(float(angle), 1)
            },
            "physical": {
                "is_calibrated": is_calibrated,
                "calibration_um_per_px": cal,
                "units": "µm" if is_calibrated else "px",
                "length_um": round(length_um, 2) if length_um is not None else None,
                "width_um": round(width_um, 2) if width_um is not None else None,
                "area_um2": round(area_um2, 2) if area_um2 is not None else None,
                "esd_um": round(esd_um, 2) if esd_um is not None else None,
                "estimated_volume_um3": round(vol_um3, 1) if vol_um3 is not None else None,
                "estimated_mass_ug": round(mass_ug, 4) if mass_ug is not None else None,
                "size_bracket": size_bracket,
                "size_bracket_label": size_label
            }
        }

    @classmethod
    def aggregate_statistics(
        cls,
        particles: List[Dict[str, Any]],
        calibration_um_per_px: float
    ) -> Dict[str, Any]:
        """
        Generates aggregate laboratory statistics across all detected particles.
        Enforces scientific measurement integrity: uncalibrated inputs strictly report
        pixel units and suppress physical mass / metric extrapolation.
        """
        is_calibrated = (calibration_um_per_px is not None) and (float(calibration_um_per_px) > 0.0)
        total_count = len(particles)

        if total_count == 0:
            return {
                "total_count": 0,
                "clean_filter_certified": False,
                "is_calibrated": is_calibrated,
                "measurement_units": "µm" if is_calibrated else "px",
                "calibration_status": f"Calibrated ({calibration_um_per_px} µm/px)" if is_calibrated else "Uncalibrated (Pixel Dimensions Only)",
                "mean_length_um": 0.0 if is_calibrated else None,
                "median_length_um": 0.0 if is_calibrated else None,
                "std_length_um": 0.0 if is_calibrated else None,
                "mean_length_px": 0.0,
                "total_estimated_mass_ug": 0.0 if is_calibrated else None,
                "particles_per_litre": None,
                "particles_per_litre_status": "Unavailable: Requires filtration volume (L) and filter area",
                "class_counts": {"Fibre": 0, "Fragment": 0, "Film": 0, "Pellet": 0},
                "size_distribution": {k: 0 for k in cls.SIZE_BRACKETS.keys()} if is_calibrated else {"uncalibrated": 0}
            }

        lengths_px = [p.get("pixels", {}).get("feret_length_px", 0.0) for p in particles]
        lengths_um = [p.get("physical", {}).get("length_um") for p in particles if p.get("physical", {}).get("length_um") is not None]
        masses = [p.get("physical", {}).get("estimated_mass_ug") for p in particles if p.get("physical", {}).get("estimated_mass_ug") is not None]

        class_counts = {"Fibre": 0, "Fragment": 0, "Film": 0, "Pellet": 0}
        size_distribution = {k: 0 for k in cls.SIZE_BRACKETS.keys()} if is_calibrated else {"uncalibrated": 0}

        for p in particles:
            c = p.get("class_name", "Fragment")
            if c in class_counts:
                class_counts[c] += 1
            sb = p.get("physical", {}).get("size_bracket")
            if sb in size_distribution:
                size_distribution[sb] += 1
            elif not is_calibrated:
                size_distribution["uncalibrated"] = size_distribution.get("uncalibrated", 0) + 1

        # Pre-review vs Post-review segregation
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
        }
        return stats
