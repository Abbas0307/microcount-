path = "backend/main.py"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

content = content.replace(
    'model_id: Optional[str] = Form("microcount_yolo_exp_segmentation")',
    'model_id: Optional[str] = Form("microcount_yolo_real_v3_robust")',
    1
)
content = content.replace(
    'model_id=model_id or "microcount_yolo_exp_segmentation"',
    'model_id=model_id or "microcount_yolo_real_v3_robust"',
    1
)
content = content.replace(
    'model_id: str = "microcount_yolo_exp_segmentation",',
    'model_id: str = "microcount_yolo_real_v3_robust",',
    1
)

with open(path, "w", encoding="utf-8") as f:
    f.write(content)

print("Reverted backend/main.py default model_id to microcount_yolo_real_v3_robust")
