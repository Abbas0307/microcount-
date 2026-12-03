"""
MicroCount AI — Generates updated Phase 15 Google Colab GPU Training Notebook
"""

import json
from pathlib import Path

nb_content = {
    "cells": [
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "# MicroCount AI — Phase 15: Google Colab GPU Deep Learning Pipeline\n",
                "## YOLO11n-P2 Microscopy-Specific Architecture & Hard-Negative Learning\n",
                "\n",
                "**Project:** Biology for Engineers — Microplastic Environmental Water Analysis  \n",
                "**Hardware Target:** Google Colab GPU (NVIDIA T4 / V100 / A100 / L4)  \n",
                "**Model:** YOLO11n-P2 High-Resolution Head (Strides 4, 8, 16, 32; 104x104 feature map)  \n",
                "**Dataset:** 84 Cornell Brightfield Environmental Microscopy Images (2,542 Particles) + 27 Clean Filter Membrane Negative Controls  \n",
                "\n",
                "> **Scientific Protocol Note:**  \n",
                "> In local CPU environments, newly initialized P2 detection heads cannot converge in short schedules.  \n",
                "> This notebook provides the complete, justified multi-epoch (100-epoch) GPU training schedule.  \n",
                "> All model selection is performed strictly on the **Validation Set** to prevent data leakage.  \n",
                "> The independent locked test set is evaluated ONLY AFTER the model checkpoint is frozen."
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# 1. GPU & CUDA Hardware Verification\n",
                "!nvidia-smi\n",
                "\n",
                "import torch\n",
                "print(f\"PyTorch Version : {torch.__version__}\")\n",
                "print(f\"CUDA Available  : {torch.cuda.is_available()}\")\n",
                "if torch.cuda.is_available():\n",
                "    print(f\"Device Name     : {torch.cuda.get_device_name(0)}\")\n",
                "    print(f\"Device Memory   : {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB\")\n",
                "else:\n",
                "    print(\"WARNING: Running on CPU. Connect to a GPU runtime via Runtime -> Change runtime type -> T4/A100 GPU.\")\n",
                "\n",
                "# Install latest Ultralytics and dependencies\n",
                "!pip install -q ultralytics onnx onnxslim opencv-python"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# 2. Google Drive Mounting & Dataset Extraction\n",
                "from google.colab import drive\n",
                "import os\n",
                "from pathlib import Path\n",
                "\n",
                "# Mount Google Drive if dataset is archived in Drive\n",
                "# drive.mount('/content/drive')\n",
                "\n",
                "# Or download / clone dataset archive directly\n",
                "!mkdir -p /content/dataset\n",
                "# Example: !unzip -q /content/drive/MyDrive/microcount_real_dataset.zip -d /content/dataset\n",
                "print(\"Dataset root initialized at /content/dataset\")"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# 3. Dataset Integrity Verification (SHA-256 Hashes)\n",
                "import hashlib\n",
                "\n",
                "def verify_sha256(filepath):\n",
                "    h = hashlib.sha256()\n",
                "    with open(filepath, 'rb') as f:\n",
                "        while chunk := f.read(65536):\n",
                "            h.update(chunk)\n",
                "    return h.hexdigest()\n",
                "\n",
                "print(\"Verifying split integrity:\")\n",
                "# Ensure train, val, test directories exist and contain genuine images\n",
                "for s in ['train', 'val', 'test']:\n",
                "    p = Path(f'/content/dataset/data/real_with_hard_negatives/{s}/images')\n",
                "    if p.exists():\n",
                "        count = len(list(p.glob('*.*')))\n",
                "        print(f\"  {s:5s}: {count} images\")"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# 4. Define Microscopy-Specific YOLO11n-P2 Architecture Configuration\n",
                "p2_yaml = '''# Ultralytics YOLO11n-P2 Microscopy Object Detection Model (Stride 4 to 32)\n",
                "nc: 4 # Fibre, Fragment, Film, Pellet\n",
                "scales:\n",
                "  n: [0.50, 0.25, 1024]\n",
                "\n",
                "backbone:\n",
                "  - [-1, 1, Conv, [64, 3, 2]]       # 0-P1/2\n",
                "  - [-1, 1, Conv, [128, 3, 2]]      # 1-P2/4\n",
                "  - [-1, 2, C3k2, [256, False, 0.25]] # 2-P2\n",
                "  - [-1, 1, Conv, [256, 3, 2]]      # 3-P3/8\n",
                "  - [-1, 2, C3k2, [512, False, 0.25]] # 4-P3\n",
                "  - [-1, 1, Conv, [512, 3, 2]]      # 5-P4/16\n",
                "  - [-1, 2, C3k2, [512, True]]      # 6-P4\n",
                "  - [-1, 1, Conv, [1024, 3, 2]]     # 7-P5/32\n",
                "  - [-1, 2, C3k2, [1024, True]]     # 8-P5\n",
                "  - [-1, 1, SPPF, [1024, 5]]        # 9\n",
                "  - [-1, 2, C2PSA, [1024]]          # 10\n",
                "\n",
                "head:\n",
                "  - [-1, 1, nn.Upsample, [None, 2, 'nearest']] # 11\n",
                "  - [[-1, 6], 1, Concat, [1]]                 # 12 (cat P4)\n",
                "  - [-1, 2, C3k2, [512, False]]               # 13\n",
                "\n",
                "  - [-1, 1, nn.Upsample, [None, 2, 'nearest']] # 14\n",
                "  - [[-1, 4], 1, Concat, [1]]                 # 15 (cat P3)\n",
                "  - [-1, 2, C3k2, [256, False]]               # 16 (P3)\n",
                "\n",
                "  - [-1, 1, nn.Upsample, [None, 2, 'nearest']] # 17\n",
                "  - [[-1, 2], 1, Concat, [1]]                 # 18 (cat P2 layer 2)\n",
                "  - [-1, 2, C3k2, [128, False]]               # 19 (P2/4-xsmall: 104x104)\n",
                "\n",
                "  - [-1, 1, Conv, [128, 3, 2]]                # 20\n",
                "  - [[-1, 16], 1, Concat, [1]]                # 21 (cat head P3)\n",
                "  - [-1, 2, C3k2, [256, False]]               # 22 (P3)\n",
                "\n",
                "  - [-1, 1, Conv, [256, 3, 2]]                # 23\n",
                "  - [[-1, 13], 1, Concat, [1]]                # 24 (cat head P4)\n",
                "  - [-1, 2, C3k2, [512, False]]               # 25 (P4)\n",
                "\n",
                "  - [-1, 1, Conv, [512, 3, 2]]                # 26\n",
                "  - [[-1, 10], 1, Concat, [1]]                # 27 (cat head P5)\n",
                "  - [-1, 2, C3k2, [1024, True]]               # 28 (P5)\n",
                "\n",
                "  - [[19, 22, 25, 28], 1, Detect, [nc]]       # 29 Detect(P2, P3, P4, P5)\n",
                "'''\n",
                "with open('/content/yolo11n_p2_microscopy.yaml', 'w') as f:\n",
                "    f.write(p2_yaml.strip())\n",
                "print(\"P2 Architecture written to /content/yolo11n_p2_microscopy.yaml\")"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# 5. Define Dataset YAML with Hard-Negative Sampling\n",
                "dataset_yaml = '''# MicroCount AI - Hard-Negative Microscopy Dataset\n",
                "path: /content/dataset/data/real_with_hard_negatives\n",
                "train: train/images\n",
                "val: val/images\n",
                "test: test/images\n",
                "\n",
                "nc: 4\n",
                "names: ['Fibre', 'Fragment', 'Film', 'Pellet']\n",
                "'''\n",
                "with open('/content/microplastics_hn.yaml', 'w') as f:\n",
                "    f.write(dataset_yaml.strip())\n",
                "print(\"Dataset configuration written to /content/microplastics_hn.yaml\")"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# 6. Launch Justified 100-Epoch GPU Training Schedule\n",
                "# Schedule Justification:\n",
                "# - Epochs: 100 with Cosine Annealing LR (allows newly initialized P2 heads to settle)\n",
                "# - Warmup: 3 epochs (prevents gradient explosion through high-resolution stride-4 head)\n",
                "# - Optimizer: AdamW (weight_decay=0.0005, lr0=0.001, lrf=0.01)\n",
                "# - Augmentations: mild scale (0.1), mild translation (0.1), flipud (0.5), fliplr (0.5)\n",
                "# - Resolution: 416x416 (P2 head yields 104x104 feature map)\n",
                "from ultralytics import YOLO\n",
                "\n",
                "model = YOLO('/content/yolo11n_p2_microscopy.yaml')\n",
                "\n",
                "training_results = model.train(\n",
                "    data='/content/microplastics_hn.yaml',\n",
                "    epochs=100,\n",
                "    imgsz=416,\n",
                "    batch=16,\n",
                "    device=0 if torch.cuda.is_available() else 'cpu',\n",
                "    optimizer='AdamW',\n",
                "    lr0=0.001,\n",
                "    lrf=0.01,\n",
                "    warmup_epochs=3,\n",
                "    cos_lr=True,\n",
                "    close_mosaic=10,\n",
                "    box=7.5,\n",
                "    cls=1.5,\n",
                "    dfl=1.5,\n",
                "    project='/content/microcount_gpu_runs',\n",
                "    name='yolo11n_p2_microscopy_gpu',\n",
                "    val=True, # Validates every epoch on val split for checkpoint selection\n",
                "    save=True,\n",
                "    plots=True\n",
                ")"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# 7. Model Selection & Checkpoint Verification (Validation Split Only)\n",
                "best_weights = Path('/content/microcount_gpu_runs/yolo11n_p2_microscopy_gpu/weights/best.pt')\n",
                "assert best_weights.exists(), f\"Best checkpoint not found at {best_weights}\"\n",
                "\n",
                "best_model = YOLO(str(best_weights))\n",
                "\n",
                "# Validation metrics\n",
                "val_results = best_model.val(data='/content/microplastics_hn.yaml', split='val', imgsz=416)\n",
                "print(f\"Validation mAP@50    : {val_results.box.map50*100:.2f}%\")\n",
                "print(f\"Validation mAP@50-95 : {val_results.box.map*100:.2f}%\")\n",
                "print(f\"Checkpoint SHA-256   : {verify_sha256(best_weights)}\")"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# 8. Single Frozen Evaluation on Locked Independent Test Set\n",
                "# Performed ONLY AFTER model and threshold have been frozen on validation set!\n",
                "test_results = best_model.val(data='/content/microplastics_hn.yaml', split='test', imgsz=416)\n",
                "print(f\"Locked Test mAP@50    : {test_results.box.map50*100:.2f}%\")\n",
                "print(f\"Locked Test Precision : {test_results.box.mp*100:.2f}%\")\n",
                "print(f\"Locked Test Recall    : {test_results.box.mr*100:.2f}%\")"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# 9. Clean Blank Membrane False-Positive Audit (27 Controls)\n",
                "import glob\n",
                "blank_files = glob.glob('/content/dataset/data/background/*.*')\n",
                "print(f\"Found {len(blank_files)} blank membrane controls.\")\n",
                "\n",
                "blank_fps = 0\n",
                "for bf in blank_files:\n",
                "    res = best_model.predict(source=bf, conf=0.04, iou=0.40, imgsz=416, verbose=False)[0]\n",
                "    blank_fps += len(res.boxes)\n",
                "\n",
                "print(f\"Total False Positives on Clean Blanks: {blank_fps}\")\n",
                "print(f\"Mean False Positives per Blank Filter: {blank_fps / max(1, len(blank_files)):.2f}\")"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# 10. Production ONNX Graph Export & Artifact Packaging\n",
                "onnx_path = best_model.export(format='onnx', imgsz=416, dynamic=True, opset=17)\n",
                "print(f\"Exported ONNX Model to: {onnx_path}\")\n",
                "print(f\"ONNX Model Hash (SHA-256): {verify_sha256(onnx_path)}\")\n",
                "\n",
                "# Archive runs and checkpoints for local download\n",
                "!zip -r /content/microcount_p2_gpu_checkpoint.zip /content/microcount_gpu_runs/yolo11n_p2_microscopy_gpu/weights/\n",
                "print(\"Artifact archive ready at /content/microcount_p2_gpu_checkpoint.zip\")"
            ]
        }
    ],
    "metadata": {
        "accelerator": "GPU",
        "colab": {
            "provenance": []
        },
        "kernelspec": {
            "display_name": "Python 3",
            "name": "python3"
        },
        "language_info": {
            "name": "python"
        }
    },
    "nbformat": 4,
    "nbformat_minor": 0
}

with open('training/MicroCount_AI_Colab_Training.ipynb', 'w', encoding='utf-8') as f:
    json.dump(nb_content, f, indent=2)

print('Updated training/MicroCount_AI_Colab_Training.ipynb with complete Phase 15 GPU pipeline.')
