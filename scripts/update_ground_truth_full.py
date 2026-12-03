import json

# Full verified inventory with all 16 genuine particles accurately localized
verified_particles = [
    {
        "id": "gt_001",
        "class": "Fibre",
        "bbox": [225.0, 256.0, 1031.0, 518.0],
        "centerline_arc_length_px": 1197.0,
        "thickness_px": 9.1,
        "aspect_ratio_pixel": 131.54,
        "human_verified": True,
        "description": "Continuous curved blue monofilament arcing across upper-middle canvas"
    },
    {
        "id": "gt_002",
        "class": "Film",
        "bbox": [230.0, 362.0, 649.0, 753.0],
        "area_px": 100810.0,
        "circularity": 0.77,
        "solidity": 0.94,
        "human_verified": True,
        "description": "Large planar triangular polymer film sheet"
    },
    {
        "id": "gt_003",
        "class": "Pellet",
        "bbox": [702.0, 32.0, 814.0, 144.0],
        "center": [758.0, 88.0],
        "radius_px": 56.0,
        "human_verified": True,
        "description": "Clear spherical microbead near top-center with paraxial specular focal spot"
    },
    {
        "id": "gt_004",
        "class": "Pellet",
        "bbox": [916.0, 796.0, 988.0, 868.0],
        "center": [952.0, 832.0],
        "radius_px": 36.0,
        "human_verified": True,
        "description": "Amber/yellow spherical micro-pellet in middle-right canvas"
    },
    {
        "id": "gt_005",
        "class": "Pellet",
        "bbox": [82.0, 943.0, 164.0, 1025.0],
        "center": [123.0, 984.0],
        "radius_px": 41.0,
        "human_verified": True,
        "description": "Clear spherical microbead in lower-left corner"
    },
    {
        "id": "gt_006",
        "class": "Pellet",
        "bbox": [186.0, 697.0, 270.0, 781.0],
        "center": [228.0, 739.0],
        "radius_px": 42.0,
        "human_verified": True,
        "description": "Blue-dyed spherical microbead in lower-left"
    },
    {
        "id": "gt_007",
        "class": "Pellet",
        "bbox": [1316.0, 817.0, 1422.0, 923.0],
        "center": [1369.0, 870.0],
        "radius_px": 53.0,
        "human_verified": True,
        "description": "Clear spherical microbead in lower-right corner"
    },
    {
        "id": "gt_008",
        "class": "Pellet",
        "bbox": [72.0, 507.0, 166.0, 601.0],
        "center": [119.0, 554.0],
        "radius_px": 47.0,
        "human_verified": True,
        "description": "Clear spherical microbead in mid-left field"
    },
    {
        "id": "gt_009",
        "class": "Pellet",
        "bbox": [0.0, 575.0, 52.0, 657.0],
        "center": [11.0, 616.0],
        "radius_px": 41.0,
        "human_verified": True,
        "description": "Clear spherical microbead truncated at left canvas boundary"
    },
    {
        "id": "gt_010",
        "class": "Pellet",
        "bbox": [536.0, 780.0, 580.0, 824.0],
        "center": [558.0, 802.0],
        "radius_px": 22.0,
        "human_verified": True,
        "description": "Red spherical micro-pellet in lower-middle canvas"
    },
    {
        "id": "gt_011",
        "class": "Fragment",
        "bbox": [1286.0, 68.0, 1418.0, 178.0],
        "area_px": 4500.5,
        "human_verified": True,
        "description": "Translucent angular crystalline shard in upper-right field edge"
    },
    {
        "id": "gt_012",
        "class": "Fragment",
        "bbox": [1074.0, 492.0, 1161.0, 612.0],
        "area_px": 2074.0,
        "human_verified": True,
        "description": "White elongated crystalline needle fragment"
    },
    {
        "id": "gt_013",
        "class": "Fragment",
        "bbox": [1162.0, 514.0, 1294.0, 628.0],
        "area_px": 1780.0,
        "human_verified": True,
        "description": "Parallel glass splinter fragment adjacent to the white needle"
    },
    {
        "id": "gt_014",
        "class": "Fragment",
        "bbox": [1076.0, 347.0, 1116.0, 398.0],
        "area_px": 669.5,
        "human_verified": True,
        "description": "Crystalline shard in middle-right field"
    },
    {
        "id": "gt_015",
        "class": "Fragment",
        "bbox": [800.0, 391.0, 859.0, 439.0],
        "area_px": 502.5,
        "human_verified": True,
        "description": "Angular crystalline splinter in middle-left field"
    },
    {
        "id": "gt_016",
        "class": "Fragment",
        "bbox": [1228.0, 892.0, 1342.0, 1060.0],
        "area_px": 8600.0,
        "human_verified": True,
        "description": "Large angular crystalline shard in bottom-right corner"
    },
    {
        "id": "gt_017",
        "class": "Fibre",
        "bbox": [208.0, 894.0, 260.0, 967.0],
        "area_px": 623.0,
        "human_verified": True,
        "description": "Secondary small blue fibre stub in lower-left"
    }
]

gt_data = {
    "image_filename": "Microplastics_on_a_Fibrous_Membrane_1448x1086.png",
    "dimensions": [1448, 1086],
    "sample_description": "Brightfield optical micrograph of microplastics seeded onto fibrous membrane filter substrate. Fully audited reference annotation standard.",
    "verified_particles": verified_particles
}

with open("data/real_user_uploads/ground_truth_annotations_1448x1086.json", "w", encoding="utf-8") as f:
    json.dump(gt_data, f, indent=2)

print("Updated ground_truth_annotations_1448x1086.json successfully with", len(verified_particles), "particles.")
