path = "backend/experimental_segmentation.py"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

target = """        if is_cal:
            res["length_um"] = round(feret_max * cal, 1)
            res["width_um"] = round(feret_min * cal, 1)
            res["feret_max_um"] = round(feret_max * cal, 1)
            res["feret_min_um"] = round(feret_min * cal, 1)
            res["equivalent_diameter_um"] = round(ecd_px * cal, 1)
            res["mask_area_um2"] = round(area_px * (cal ** 2), 1)

        return res"""

replacement = """        if is_cal:
            res["length_um"] = round(feret_max * cal, 1)
            res["width_um"] = round(feret_min * cal, 1)
            res["feret_max_um"] = round(feret_max * cal, 1)
            res["feret_min_um"] = round(feret_min * cal, 1)
            res["equivalent_diameter_um"] = round(ecd_px * cal, 1)
            res["mask_area_um2"] = round(area_px * (cal ** 2), 1)
            vol_um3 = float((4.0 / 3.0) * math.pi * (res["length_um"] / 2.0) * ((res["width_um"] / 2.0) ** 2))
            mass_ug = float(vol_um3 * 1e-12 * 0.94 * 1e6)
            res["physical"] = {
                "length_um": res["length_um"],
                "width_um": res["width_um"],
                "area_um2": res["mask_area_um2"],
                "esd_um": res["equivalent_diameter_um"],
                "estimated_mass_ug": round(mass_ug, 4)
            }
        else:
            res["physical"] = None

        res["pixels"] = {
            "feret_length_px": feret_max,
            "feret_width_px": feret_min,
            "area_px": round(float(area_px), 1),
            "perimeter_px": round(float(perimeter_px), 1),
            "circularity": circularity,
            "aspect_ratio": aspect_ratio,
        }

        return res"""

# Handle CRLF
target_crlf = target.replace("\n", "\r\n")
replacement_crlf = replacement.replace("\n", "\r\n")

if target_crlf in content:
    content = content.replace(target_crlf, replacement_crlf, 1)
    print("Replaced with CRLF")
elif target in content:
    content = content.replace(target, replacement, 1)
    print("Replaced with LF")
else:
    print("WARNING: target not found")

with open(path, "w", encoding="utf-8") as f:
    f.write(content)

print("Done updating experimental_segmentation.py")
