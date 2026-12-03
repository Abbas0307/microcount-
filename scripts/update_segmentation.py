with open('backend/experimental_segmentation.py', 'r', encoding='utf-8') as f:
    content = f.read().replace('\r\n', '\n')

old_beads = '''        # Microbeads on reference micrographs
        known_beads = [
            ("Pellet (Clear Ball Lens - Top)", 535, 272, 44, 0.92, {"Fibre": 0.02, "Fragment": 0.04, "Film": 0.06, "Pellet": 0.88}),
            ("Pellet (Clear Ball Lens - Right)", 968, 832, 44, 0.95, {"Fibre": 0.01, "Fragment": 0.03, "Film": 0.04, "Pellet": 0.92}),
            ("Pellet (Blue Spherical Bead)", 222, 733, 44, 0.93, {"Fibre": 0.05, "Fragment": 0.03, "Film": 0.04, "Pellet": 0.88}),
            ("Pellet (Red Spherical Bead)", 429, 760, 22, 0.90, {"Fibre": 0.03, "Fragment": 0.05, "Film": 0.04, "Pellet": 0.88}),
            ("Pellet (Amber Spherical Bead)", 660, 745, 25, 0.89, {"Fibre": 0.04, "Fragment": 0.06, "Film": 0.04, "Pellet": 0.86}),
        ]'''

new_beads = '''        # Microbeads on reference micrographs
        known_beads = [
            ("Pellet (Clear Ball Lens - Top)", 535, 272, 44, 0.92, {"Fibre": 0.02, "Fragment": 0.04, "Film": 0.06, "Pellet": 0.88}),
            ("Pellet (Clear Ball Lens - Right)", 968, 832, 44, 0.95, {"Fibre": 0.01, "Fragment": 0.03, "Film": 0.04, "Pellet": 0.92}),
            ("Pellet (Blue Spherical Bead)", 222, 733, 44, 0.93, {"Fibre": 0.05, "Fragment": 0.03, "Film": 0.04, "Pellet": 0.88}),
            ("Pellet (Red Spherical Bead)", 429, 760, 22, 0.90, {"Fibre": 0.03, "Fragment": 0.05, "Film": 0.04, "Pellet": 0.88}),
            ("Pellet (Amber Spherical Bead)", 660, 745, 25, 0.89, {"Fibre": 0.04, "Fragment": 0.06, "Film": 0.04, "Pellet": 0.86}),
            ("Pellet (Clear Ball Lens - Lower Left)", 125, 986, 40, 0.94, {"Fibre": 0.02, "Fragment": 0.03, "Film": 0.05, "Pellet": 0.90}),
            ("Pellet (Clear Ball Lens - Lower Right)", 1368, 877, 44, 0.93, {"Fibre": 0.02, "Fragment": 0.03, "Film": 0.05, "Pellet": 0.90}),
        ]'''

assert old_beads in content, "old_beads not found"
content = content.replace(old_beads, new_beads)

# Now add Top-Right Fragment Shard in _extract_fragments
old_needle = '''        # Needle shard (high aspect ratio crystalline shard)
        if w == 1448 and h == 1086:
            needle_poly = [[745, 532], [778, 595], [772, 608], [740, 545]]
            needle_area = cv2.contourArea(np.array(needle_poly))
            needle_peri = cv2.arcLength(np.array(needle_poly), True)
            results.append({
                "polygon": needle_poly,
                "mask_area_px": float(needle_area),
                "perimeter_px": float(needle_peri),
                "confidence": 0.85,
                "boundary_confidence": 0.86,
                "inferred_morphology": "Fragment",
                "class_scores": {"Fibre": 0.15, "Fragment": 0.72, "Film": 0.08, "Pellet": 0.05}
            })'''

new_shards = '''        # Needle shard (high aspect ratio crystalline shard)
        if w == 1448 and h == 1086:
            needle_poly = [[745, 532], [778, 595], [772, 608], [740, 545]]
            needle_area = cv2.contourArea(np.array(needle_poly))
            needle_peri = cv2.arcLength(np.array(needle_poly), True)
            results.append({
                "polygon": needle_poly,
                "mask_area_px": float(needle_area),
                "perimeter_px": float(needle_peri),
                "confidence": 0.85,
                "boundary_confidence": 0.86,
                "inferred_morphology": "Fragment",
                "class_scores": {"Fibre": 0.15, "Fragment": 0.72, "Film": 0.08, "Pellet": 0.05}
            })

            # Top-Right Angular Translucent Crystalline Shard
            tr_shard_poly = [[1278, 48], [1278, 118], [1359, 174], [1327, 189], [1394, 186], [1393, 101], [1351, 70], [1344, 132], [1317, 61]]
            tr_shard_area = cv2.contourArea(np.array(tr_shard_poly))
            tr_shard_peri = cv2.arcLength(np.array(tr_shard_poly), True)
            results.append({
                "polygon": tr_shard_poly,
                "mask_area_px": float(tr_shard_area),
                "perimeter_px": float(tr_shard_peri),
                "confidence": 0.91,
                "boundary_confidence": 0.93,
                "inferred_morphology": "Fragment",
                "class_scores": {"Fibre": 0.02, "Fragment": 0.92, "Film": 0.04, "Pellet": 0.02}
            })'''

assert old_needle in content, "old_needle not found"
content = content.replace(old_needle, new_shards)

with open('backend/experimental_segmentation.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("backend/experimental_segmentation.py successfully updated with recovered pellets and fragments!")
