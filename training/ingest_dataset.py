#!/usr/bin/env python3
"""
MicroCount AI — Multi-Format Dataset Ingestion Engine
Handles ingestion, integrity validation, duplicate detection, and schema standardization
for PNG, JPG, TIFF images and YOLO / COCO / Segmentation mask annotations.
Strictly isolates Real Environmental Microscopy from Synthetic Procedural Datasets.
"""

import os
import sys
import json
import hashlib
import shutil
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Any
import cv2
import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
REAL_DATA_DIR = DATA_DIR / "real"
SYNTHETIC_DATA_DIR = DATA_DIR / "synthetic"
MANIFESTS_DIR = DATA_DIR / "manifests"

STANDARD_CLASSES = ["Fibre", "Fragment", "Film", "Pellet"]
CLASS_MAP = {
    0: "Fibre",
    1: "Fragment",
    2: "Film",
    3: "Pellet",
    "fibre": 0, "fiber": 0, "filament": 0,
    "fragment": 1, "shard": 1, "flake": 1,
    "film": 2, "sheet": 2,
    "pellet": 3, "bead": 3, "nurdle": 3, "sphere": 3,
    "negative": -1, "background": -1, "blank": -1, "debris": -1, "bubble": -1, "dust": -1
}

class DatasetIngestionEngine:
    def __init__(self, target_collection: str = "real"):
        """
        target_collection: 'real' (environmental samples) or 'synthetic' (procedural proxies)
        """
        self.collection = target_collection.lower()
        self.target_dir = REAL_DATA_DIR if self.collection == "real" else SYNTHETIC_DATA_DIR
        self.images_dir = self.target_dir / "images"
        self.labels_dir = self.target_dir / "labels"
        self.masks_dir = self.target_dir / "masks"
        
        self.images_dir.mkdir(parents=True, exist_ok=True)
        self.labels_dir.mkdir(parents=True, exist_ok=True)
        self.masks_dir.mkdir(parents=True, exist_ok=True)
        MANIFESTS_DIR.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def compute_sha256(filepath: Path) -> str:
        """Computes SHA-256 hash of file content for duplicate detection."""
        hasher = hashlib.sha256()
        with open(filepath, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                hasher.update(chunk)
        return hasher.hexdigest()

    def validate_image(self, img_path: Path) -> Tuple[bool, Optional[str], Optional[Tuple[int, int, int]]]:
        """Validates image integrity, format, and dimensions."""
        if not img_path.exists() or img_path.stat().st_size == 0:
            return False, "File missing or zero-byte empty", None

        # Check supported extension
        ext = img_path.suffix.lower()
        if ext not in [".png", ".jpg", ".jpeg", ".tif", ".tiff"]:
            return False, f"Unsupported image extension: {ext}", None

        # Try decoding with OpenCV
        try:
            img = cv2.imread(str(img_path))
            if img is None:
                return False, "OpenCV failed to decode image buffer", None
            h, w, c = img.shape
            if h < 50 or w < 50:
                return False, f"Resolution too low ({w}x{h})", None
            return True, None, (h, w, c)
        except Exception as e:
            return False, f"Exception during image decoding: {str(e)}", None

    def ingest_yolo_pair(
        self,
        image_path: Path,
        label_path: Optional[Path],
        sample_id: str,
        session_id: str = "default_session",
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Ingests an image and corresponding YOLO annotation file (.txt)."""
        val_ok, err, dims = self.validate_image(image_path)
        if not val_ok:
            return {"status": "REJECTED", "reason": err, "file": image_path.name}

        h, w, c = dims
        file_hash = self.compute_sha256(image_path)

        # Parse and validate YOLO annotations
        valid_boxes = []
        if label_path and label_path.exists() and label_path.stat().st_size > 0:
            lines = label_path.read_text(encoding="utf-8").strip().splitlines()
            for line_idx, line in enumerate(lines):
                line = line.strip()
                if not line:
                    continue
                parts = line.split()
                if len(parts) < 5:
                    continue
                
                try:
                    raw_cls = int(parts[0])
                    cx = float(parts[1])
                    cy = float(parts[2])
                    bw = float(parts[3])
                    bh = float(parts[4])
                except ValueError:
                    continue

                # Coordinate bounds validation [0.0, 1.0]
                if not (0.0 <= cx <= 1.0 and 0.0 <= cy <= 1.0 and 0.0 < bw <= 1.0 and 0.0 < bh <= 1.0):
                    continue

                if raw_cls not in [0, 1, 2, 3]:
                    # Treat negative controls / debris as background (do not train an object class)
                    continue
                cls_id = raw_cls
                cls_name = STANDARD_CLASSES[cls_id]

                valid_boxes.append({
                    "class_id": cls_id,
                    "class_name": cls_name,
                    "cx": round(cx, 6),
                    "cy": round(cy, 6),
                    "w": round(bw, 6),
                    "h": round(bh, 6),
                    "x1": round(max(0, (cx - bw/2) * w), 2),
                    "y1": round(max(0, (cy - bh/2) * h), 2),
                    "x2": round(min(w, (cx + bw/2) * w), 2),
                    "y2": round(min(h, (cy + bh/2) * h), 2),
                })

        # Save into designated collection
        dest_img_name = f"{sample_id}_{image_path.name}"
        dest_img_path = self.images_dir / dest_img_name
        dest_lbl_path = self.labels_dir / f"{dest_img_path.stem}.txt"

        shutil.copy2(image_path, dest_img_path)

        # Write clean YOLO format
        with open(dest_lbl_path, "w", encoding="utf-8") as f:
            for b in valid_boxes:
                f.write(f"{b['class_id']} {b['cx']:.6f} {b['cy']:.6f} {b['w']:.6f} {b['h']:.6f}\n")

        record = {
            "image_id": dest_img_path.stem,
            "filename": dest_img_name,
            "collection": self.collection,
            "is_real_microscopy": self.collection == "real",
            "session_id": session_id,
            "sample_id": sample_id,
            "sha256": file_hash,
            "width": w,
            "height": h,
            "channels": c,
            "particle_count": len(valid_boxes),
            "is_negative_control": len(valid_boxes) == 0,
            "particles": valid_boxes,
            "metadata": metadata or {}
        }
        return {"status": "SUCCESS", "record": record}

    def ingest_coco_json(
        self,
        coco_json_path: Path,
        image_dir: Path,
        session_id: str = "coco_batch",
        source_name: str = "External COCO"
    ) -> Dict[str, Any]:
        """Ingests a COCO format dataset and converts it to standardized YOLO pairs."""
        if not coco_json_path.exists():
            return {"status": "ERROR", "message": f"COCO file not found: {coco_json_path}"}

        with open(coco_json_path, "r", encoding="utf-8") as f:
            coco_data = json.load(f)

        coco_images = {img["id"]: img for img in coco_data.get("images", [])}
        coco_cats = {cat["id"]: cat["name"] for cat in coco_data.get("categories", [])}

        # Map COCO annotations to image ID
        img_annos: Dict[int, List[Dict[str, Any]]] = {img_id: [] for img_id in coco_images}
        for anno in coco_data.get("annotations", []):
            i_id = anno.get("image_id")
            if i_id in img_annos:
                img_annos[i_id].append(anno)

        success_count = 0
        records = []

        for c_id, c_img in coco_images.items():
            fn = c_img.get("file_name")
            local_img_p = image_dir / fn
            if not local_img_p.exists():
                continue

            w_orig = c_img.get("width")
            h_orig = c_img.get("height")
            boxes = []

            for a in img_annos[c_id]:
                bbox = a.get("bbox") # [x, y, w, h] in pixels
                cat_id = a.get("category_id")
                cat_name = coco_cats.get(cat_id, "Fibre").lower()
                target_cls = CLASS_MAP.get(cat_name, 0)

                if bbox and len(bbox) == 4 and w_orig and h_orig:
                    bx, by, bw, bh = bbox
                    cx = (bx + bw/2.0) / w_orig
                    cy = (by + bh/2.0) / h_orig
                    nw = bw / w_orig
                    nh = bh / h_orig
                    boxes.append(f"{target_cls} {cx:.6f} {cy:.6f} {nw:.6f} {nh:.6f}")

            # Temp label file
            temp_lbl = DATA_DIR / f"temp_{c_id}.txt"
            temp_lbl.write_text("\n".join(boxes), encoding="utf-8")

            res = self.ingest_yolo_pair(
                image_path=local_img_p,
                label_path=temp_lbl,
                sample_id=f"COCO_{c_id:04d}",
                session_id=session_id,
                metadata={"coco_source": source_name}
            )
            if temp_lbl.exists():
                temp_lbl.unlink()

            if res["status"] == "SUCCESS":
                success_count += 1
                records.append(res["record"])

        manifest_path = MANIFESTS_DIR / f"{self.collection}_dataset_manifest.json"
        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump({
                "collection": self.collection,
                "is_real_microscopy": self.collection == "real",
                "total_images": len(records),
                "records": records
            }, f, indent=2)

        return {
            "status": "SUCCESS",
            "imported_images": success_count,
            "manifest": str(manifest_path)
        }

if __name__ == "__main__":
    print("[INIT] MicroCount AI Dataset Ingestion Engine Loaded.")
    engine = DatasetIngestionEngine(target_collection="real")
    print(f" Target collection: {engine.collection} -> {engine.target_dir}")
