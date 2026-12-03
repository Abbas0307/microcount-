#!/usr/bin/env python3
"""
MicroCount AI - Image Preprocessor & Quality Validation Engine
Validates optical microscopy images of environmental water-filter membranes,
detects blur, exposure defects, and out-of-distribution inputs, and maintains raw optical fidelity.
"""

import cv2
import numpy as np
from typing import Tuple, Dict, Any, Optional

class ImageQualityValidator:
    """Rigorous scientific image quality validator for environmental filter samples."""

    MIN_DIMENSION = 400
    BLUR_THRESHOLD = 50.0
    MIN_MEAN_LUMINANCE = 25.0
    MAX_MEAN_LUMINANCE = 245.0
    MAX_SATURATION_PCT = 45.0

    @classmethod
    def detect_composite_or_collage(
        cls, 
        image_bgr: np.ndarray, 
        gray: np.ndarray
    ) -> Tuple[bool, Optional[str]]:
        """
        Detects potential side-by-side collages, multi-panel comparisons, and composite images.
        Uses aspect ratio, vertical/horizontal seam analysis, and symmetry step indicators.
        Does not crop or modify the image.
        """
        if image_bgr is None or image_bgr.size == 0:
            return False, None

        h, w = image_bgr.shape[:2]
        aspect_ratio = max(w / h, h / w)

        # 1. Aspect Ratio & Dividing Seam Tests
        # Extreme aspect ratios (>= 2.4:1) are characteristic of multi-panel panoramic comparison figures
        # Moderate wide ratios (1.85 to 2.4) are evaluated for explicit vertical or horizontal dividing seams
        mid_x = w // 2
        win_x = max(3, int(w * 0.04))
        center_v = gray[:, max(0, mid_x - win_x): min(w, mid_x + win_x)]
        has_v_seam = False
        if center_v.shape[1] > 0:
            v_edges = cv2.Canny(center_v, 50, 150)
            col_edge_density = np.sum(v_edges > 0, axis=0) / h
            has_v_seam = bool(np.any(col_edge_density > 0.60))

        mid_y = h // 2
        win_y = max(3, int(h * 0.04))
        center_h = gray[max(0, mid_y - win_y): min(h, mid_y + win_y), :]
        has_h_seam = False
        if center_h.shape[0] > 0:
            h_edges = cv2.Canny(center_h, 50, 150)
            row_edge_density = np.sum(h_edges > 0, axis=1) / w
            has_h_seam = bool(np.any(row_edge_density > 0.60))

        if aspect_ratio >= 2.4:
            direction = "side-by-side" if w > h else "vertical stack"
            return True, f"Non-standard aspect ratio ({w}x{h}, {aspect_ratio:.2f}:1) characteristic of {direction} panel comparison."

        if aspect_ratio >= 1.85 and (has_v_seam or has_h_seam):
            direction = "side-by-side" if has_v_seam else "vertical stack"
            return True, f"Dividing seam detected with aspect ratio ({w}x{h}, {aspect_ratio:.2f}:1) characteristic of {direction} comparison."

        if has_v_seam:
            return True, "Continuous vertical dividing seam detected along central vertical axis."

        if has_h_seam:
            return True, "Continuous horizontal dividing seam detected along central horizontal axis."

        return False, None

    @classmethod
    def validate_and_preprocess(
        cls, 
        image_bgr: np.ndarray,
        apply_clahe: bool = False
    ) -> Tuple[bool, str, Optional[str], Dict[str, Any], np.ndarray]:
        """
        Validates the incoming image against scientific criteria.
        Returns:
            (is_valid, status, rejection_reason, metrics, preprocessed_bgr)
        """
        if image_bgr is None or image_bgr.size == 0:
            metrics = {
                "quality_status": "ANALYSIS BLOCKED",
                "quality_assessment": "Analysis blocked: Corrupted or unreadable image file.",
                "human_review_recommended": True,
                "review_reasons": ["Corrupted or unreadable image buffer"]
            }
            return (
                False, 
                "REJECTED", 
                "Corrupted or unreadable image file. Unable to decode image buffer.",
                metrics,
                None
            )

        h, w = image_bgr.shape[:2]

        # 1. Dimension Check
        if h < cls.MIN_DIMENSION or w < cls.MIN_DIMENSION:
            metrics = {
                "width": w,
                "height": h,
                "quality_status": "ANALYSIS BLOCKED",
                "quality_assessment": f"Analysis blocked: Resolution {w}x{h} px below minimum threshold ({cls.MIN_DIMENSION}x{cls.MIN_DIMENSION} px).",
                "human_review_recommended": True,
                "review_reasons": ["Sub-standard resolution"]
            }
            return (
                False,
                "REJECTED",
                f"Resolution {w}x{h} px is below the scientific minimum threshold ({cls.MIN_DIMENSION}x{cls.MIN_DIMENSION} px) required for particle morphology.",
                metrics,
                image_bgr
            )

        gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)

        # 2. Focus & Blur Analysis (Laplacian Variance)
        laplacian_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())
        is_blurry = laplacian_var < cls.BLUR_THRESHOLD

        # 3. Exposure Analysis
        mean_lum = float(np.mean(gray))
        saturated_pixels = float(np.sum(gray >= 253) / (h * w) * 100.0)
        underexposed = mean_lum < cls.MIN_MEAN_LUMINANCE
        overexposed = (mean_lum > cls.MAX_MEAN_LUMINANCE) or (saturated_pixels > cls.MAX_SATURATION_PCT)

        # 4. Out-of-Distribution / Non-Microscopy Filter Detection
        hsv = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2HSV)
        sat_channel = hsv[:, :, 1]
        high_sat_ratio = float(np.sum(sat_channel > 120) / (h * w) * 100.0)
        
        # Environmental filter membranes typically possess low-to-moderate saturation background
        # Natural scenes / cartoon illustrations often exhibit >70% hyper-saturated pixels
        is_non_microscopy = high_sat_ratio > 75.0 and laplacian_var > 600.0

        # Contrast & Crowding Analysis
        contrast_std = float(np.std(gray))
        contrast_status = "High" if contrast_std >= 35.0 else ("Acceptable" if contrast_std >= 22.0 else "Low contrast")
        sharpness_status = "Sharp" if laplacian_var >= 120.0 else ("Acceptable" if laplacian_var >= 80.0 else "Marginal focus")
        
        # Edge density estimation for crowding
        edge_pixels = float(np.sum(cv2.Canny(gray, 50, 150) > 0))
        crowding_density_pct = round((edge_pixels / (h * w)) * 100.0, 2)
        crowding_status = "Dense field" if crowding_density_pct > 25.0 else "Normal distribution"
        background_interference_pct = round(float(np.sum((gray < 25) | (gray > 245)) / (h * w) * 100.0), 2)

        # Composite / Collage / Multi-Panel Detection
        is_composite, composite_reason = cls.detect_composite_or_collage(image_bgr, gray)
        composite_warning = (
            f"Potential composite or multi-panel image detected ({composite_reason}). "
            "Analysis should be performed on one microscopy field of view at a time. "
            "The original image has been preserved without cropping."
        ) if is_composite else None

        # Scientific quality assessment & Human review recommendation
        review_reasons = []
        if is_composite:
            review_reasons.append("Multi-panel or composite image detected (single field recommended)")
        if laplacian_var < 80.0:
            review_reasons.append("Marginal optical focus (blur risk)")
        if contrast_std < 22.0:
            review_reasons.append("Low contrast across substrate")
        if saturated_pixels > 20.0:
            review_reasons.append("Localized optical glare or reflection")
        if crowding_density_pct > 25.0:
            review_reasons.append("Dense particle field (possible boundary overlap)")

        # Determine Canonical Scientific Quality Status (Part B #7)
        if is_non_microscopy or is_blurry or underexposed or overexposed:
            quality_status = "ANALYSIS BLOCKED"
            quality_assessment = "Analysis blocked: Severe optical or physical artifact violates laboratory standards."
        elif is_composite:
            quality_status = "COMPOSITE IMAGE — FIELD SELECTION REQUIRED"
            quality_assessment = "Composite image: Multi-panel structure detected. Single field selection required before quantitative inference."
        elif laplacian_var < 70.0 or contrast_std < 18.0:
            quality_status = "LOW IMAGE QUALITY"
            quality_assessment = f"Low image quality: {', '.join(review_reasons)}"
        elif len(review_reasons) > 0:
            quality_status = "ACCEPTABLE — REVIEW RECOMMENDED"
            quality_assessment = f"Acceptable: {', '.join(review_reasons)}"
        else:
            quality_status = "READY FOR ANALYSIS"
            quality_assessment = "Ready for analysis: High-contrast microscopy field meeting all scientific criteria."

        human_review_recommended = (quality_status != "READY FOR ANALYSIS")

        metrics = {
            "width": w,
            "height": h,
            "megapixels": round((w * h) / 1e6, 2),
            "laplacian_variance": round(laplacian_var, 2),
            "sharpness_status": sharpness_status,
            "contrast_score": round(contrast_std, 2),
            "contrast_status": contrast_status,
            "mean_luminance": round(mean_lum, 2),
            "saturated_pixel_percentage": round(saturated_pixels, 2),
            "background_interference_percentage": background_interference_pct,
            "crowding_density_percentage": crowding_density_pct,
            "crowding_status": crowding_status,
            "high_saturation_percentage": round(high_sat_ratio, 2),
            "is_microscopy_likely": not is_non_microscopy,
            "is_composite_detected": is_composite,
            "composite_reason": composite_reason,
            "composite_warning": composite_warning,
            "quality_status": quality_status,
            "quality_assessment": quality_assessment,
            "human_review_recommended": human_review_recommended,
            "review_reasons": review_reasons
        }

        # Critical rejection criteria
        if is_non_microscopy:
            return (
                False,
                "REJECTED",
                "Unsupported image type detected. The sample exhibits visual characteristics of a non-microscopy photograph or digital graphic rather than an environmental filter membrane.",
                metrics,
                image_bgr
            )

        if is_blurry:
            if mean_lum < cls.MIN_MEAN_LUMINANCE:
                blur_reason = f"Critically underexposed / darkfield sample (Mean luminance: {mean_lum:.1f}/255, Focus score: {laplacian_var:.1f} < {cls.BLUR_THRESHOLD}). Filter membrane background is too dark for brightfield morphology screening."
            else:
                blur_reason = f"Severe optical blur detected (Focus score: {laplacian_var:.1f} < {cls.BLUR_THRESHOLD}). Particle boundaries cannot be accurately delineated."
            return (
                False,
                "REJECTED",
                blur_reason,
                metrics,
                image_bgr
            )

        if underexposed:
            return (
                False,
                "REJECTED",
                f"Critically underexposed sample (Mean luminance: {mean_lum:.1f}/255). Filter membrane background is too dark for optical contrast.",
                metrics,
                image_bgr
            )

        if overexposed:
            return (
                False,
                "REJECTED",
                f"Severe optical overexposure/glare ({saturated_pixels:.1f}% saturated pixels). Optical reflection masks particle features.",
                metrics,
                image_bgr
            )

        # Warning / sub-optimal checks (passes validation, but flags warning)
        status = "PASS"
        warning_msg = None
        if is_composite:
            status = "WARNING"
            warning_msg = composite_warning
        elif laplacian_var < 80.0:
            status = "WARNING"
            warning_msg = "Marginal optical sharpness. High-magnification details may have reduced confidence."
        elif saturated_pixels > 20.0:
            status = "WARNING"
            warning_msg = "Localized illumination glare detected on filter membrane."

        # Preprocessing: Raw optical fidelity preserved by default.
        # Phase 28 benchmark established that CLAHE introduces high-frequency background noise and membrane pore false-positives.
        if apply_clahe:
            lab = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2LAB)
            l, a, b = cv2.split(lab)
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            enhanced_lab = cv2.merge((clahe.apply(l), a, b))
            preprocessed_bgr = cv2.cvtColor(enhanced_lab, cv2.COLOR_LAB2BGR)
        else:
            preprocessed_bgr = image_bgr.copy()

        return (True, status, warning_msg, metrics, preprocessed_bgr)
