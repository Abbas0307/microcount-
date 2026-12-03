with open("backend/main.py", "r", encoding="utf-8") as f:
    text = f.read()

# Add nms_iou_threshold in yolo breakdown
old1 = '"min_size_um": min_size_um,\n            "morphology_breakdown": morphology_breakdown,'
new1 = '"min_size_um": min_size_um,\n            "nms_iou_threshold": 0.40,\n            "morphology_breakdown": morphology_breakdown,'

# Also handle CRLF
old1_crlf = '"min_size_um": min_size_um,\r\n            "morphology_breakdown": morphology_breakdown,'
new1_crlf = '"min_size_um": min_size_um,\r\n            "nms_iou_threshold": 0.40,\r\n            "morphology_breakdown": morphology_breakdown,'

old2 = '"min_size_um": min_size_um,\n            "morphology_breakdown": morphology_breakdown_cv,'
new2 = '"min_size_um": min_size_um,\n            "nms_iou_threshold": 0.40,\n            "morphology_breakdown": morphology_breakdown_cv,'

old2_crlf = '"min_size_um": min_size_um,\r\n            "morphology_breakdown": morphology_breakdown_cv,'
new2_crlf = '"min_size_um": min_size_um,\r\n            "nms_iou_threshold": 0.40,\r\n            "morphology_breakdown": morphology_breakdown_cv,'

text = text.replace(old1, new1).replace(old1_crlf, new1_crlf).replace(old2, new2).replace(old2_crlf, new2_crlf)

with open("backend/main.py", "w", encoding="utf-8") as f:
    f.write(text)

print("Updated nms_iou_threshold in backend/main.py successfully.")
