"""
MicroCount AI — Real Microscopy Dataset Importer and Validator
Downloads, verifies, and catalogs genuine real-world microscopy images.
Enforces data integrity, duplicate detection, and separates image-level from object-level data.
"""

import json
import urllib.request
import urllib.parse
import hashlib
import io
import sys
from pathlib import Path
from PIL import Image
import cv2
import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent
REAL_DIR = BASE_DIR / "data" / "real"
REAL_IMAGES_DIR = REAL_DIR / "images"
REAL_LABELS_DIR = REAL_DIR / "labels"
MANIFESTS_DIR = BASE_DIR / "data" / "manifests"

REAL_IMAGES_DIR.mkdir(parents=True, exist_ok=True)
REAL_LABELS_DIR.mkdir(parents=True, exist_ok=True)
MANIFESTS_DIR.mkdir(parents=True, exist_ok=True)

CATALOG_PATH = BASE_DIR / "scratch" / "peese_catalog.json"

def calculate_sha256(data: bytes) -> str:
    h = hashlib.sha256()
    h.update(data)
    return h.hexdigest()

def validate_image(data: bytes):
    try:
        # Check with PIL
        pil_img = Image.open(io.BytesIO(data))
        pil_img.verify()
        
        # Re-open for properties
        pil_img = Image.open(io.BytesIO(data))
        w, h = pil_img.size
        channels = len(pil_img.getbands())
        
        # Check with OpenCV
        nparr = np.frombuffer(data, np.uint8)
        cv_img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if cv_img is None:
            return False, "OpenCV decode failed", 0, 0, 0, 0.0, 0.0
            
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        laplacian_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())
        mean_intensity = float(np.mean(gray))
        
        return True, "Valid", w, h, channels, laplacian_var, mean_intensity
    except Exception as e:
        return False, str(e), 0, 0, 0, 0.0, 0.0

def main():
    import io
    print("=" * 70)
    print(" MICROCOUNT AI: REAL MICROSCOPY DATASET IMPORTER & VALIDATOR")
    print("=" * 70)
    
    if not CATALOG_PATH.exists():
        print(f"Error: Catalog {CATALOG_PATH} not found.")
        return
        
    with open(CATALOG_PATH, "r", encoding="utf-8") as f:
        catalog = json.load(f)
        
    print(f"Loaded {len(catalog)} candidates from catalog.")
    
    downloaded_records = []
    seen_hashes = {}
    duplicates = []
    failed = []
    
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
    
    for idx, item in enumerate(catalog):
        fname = item["filename"]
        raw_url = item["raw_url"]
        polymer = item["polymer"]
        condition = item["condition"]
        
        # Unique safe filename preserving original semantics
        safe_fname = f"REAL_{polymer}_{condition.replace(' ', '_')}_{fname}".replace(" ", "_")
        dest_path = REAL_IMAGES_DIR / safe_fname
        
        try:
            req = urllib.request.Request(raw_url, headers=headers)
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = resp.read()
                
            sha256 = calculate_sha256(data)
            if sha256 in seen_hashes:
                duplicates.append((safe_fname, seen_hashes[sha256]))
                print(f"[{idx+1}/{len(catalog)}] DUPLICATE: {safe_fname} matches {seen_hashes[sha256]}")
                continue
                
            seen_hashes[sha256] = safe_fname
            
            # Validate integrity
            valid, msg, w, h, ch, lap_var, mean_int = validate_image(data)
            if not valid:
                failed.append((safe_fname, msg))
                print(f"[{idx+1}/{len(catalog)}] INVALID: {safe_fname} - {msg}")
                continue
                
            # Save real microscopy image
            with open(dest_path, "wb") as out_f:
                out_f.write(data)
                
            record = {
                "id": f"REAL_{idx+1:04d}",
                "filename": safe_fname,
                "original_filename": fname,
                "local_path": str(dest_path.relative_to(BASE_DIR)).replace("\\", "/"),
                "sha256": sha256,
                "file_size_bytes": len(data),
                "width": w,
                "height": h,
                "channels": ch,
                "focus_score": round(lap_var, 2),
                "mean_intensity": round(mean_int, 2),
                "polymer": polymer,
                "experimental_condition": condition,
                "imaging_modality": "Optical Brightfield Microscopy",
                "sample_matrix": "Aqueous suspension with SDS surfactant",
                "source": "PEESEgroup Microplastic-Project (Cornell University)",
                "doi_or_url": "https://github.com/PEESEgroup/Microplastic-Project",
                "license": "Open Access Academic Research",
                "annotation_type": "image_level_only",
                "has_object_bounding_boxes": False,
                "human_reviewed": False
            }
            downloaded_records.append(record)
            if (idx + 1) % 10 == 0 or idx == len(catalog) - 1:
                print(f"[{idx+1}/{len(catalog)}] Validated & Imported: {safe_fname} ({w}x{h}, {len(data)//1024} KB)")
                
        except Exception as e:
            failed.append((safe_fname, str(e)))
            print(f"[{idx+1}/{len(catalog)}] ERROR downloading {safe_fname}: {e}")
            
    manifest_path = MANIFESTS_DIR / "real_dataset_manifest.json"
    manifest_data = {
        "dataset_name": "MicroCount AI Real Microscopy Dataset",
        "description": "Genuine brightfield optical microscopy images of real microplastics (PE, PS) from Cornell University PEESE Group.",
        "total_images": len(downloaded_records),
        "total_duplicates_detected": len(duplicates),
        "total_failed": len(failed),
        "license": "Open Access Academic Research",
        "provenance": {
            "source": "Cornell University PEESE Group",
            "repository": "https://github.com/PEESEgroup/Microplastic-Project",
            "modality": "Optical Brightfield Microscopy"
        },
        "annotation_breakdown": {
            "image_level_only": len(downloaded_records),
            "object_level_bounding_boxes": 0,
            "synthetic_images_included": 0
        },
        "images": downloaded_records
    }
    
    with open(manifest_path, "w", encoding="utf-8") as mf:
        json.dump(manifest_data, mf, indent=2)
        
    print("\n" + "=" * 70)
    print(f" IMPORT COMPLETE:")
    print(f" - Successfully imported and validated: {len(downloaded_records)} real images")
    print(f" - Duplicates detected & deduplicated:   {len(duplicates)}")
    print(f" - Failed downloads:                     {len(failed)}")
    print(f" - Manifest generated:                   {manifest_path}")
    print("=" * 70)

if __name__ == "__main__":
    main()
