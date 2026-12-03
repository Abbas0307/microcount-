#!/usr/bin/env python3
"""
MicroCount AI — Microscopy Imaging Modality & Domain Controller
Separates stereomicroscopy, fluorescence, brightfield, and scanning electron microscopy (SEM).
Prevents domain confusion and negative transfer across optical physics modalities.
"""

import json
from pathlib import Path
from typing import Dict, List, Any

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
MANIFESTS_DIR = DATA_DIR / "manifests"
MODALITY_FILE = MANIFESTS_DIR / "modality_registry.json"

SUPPORTED_MODALITIES = {
    "stereomicroscopy": {
        "description": "Reflected light optical stereomicroscopy (0.45µm filter membranes)",
        "illumination": "Oblique dual gooseneck / ring LED illumination",
        "color_channels": 3,
        "optical_physics": "Surface color, high dynamic range, shadow gradients",
        "transfer_learning_compatible": True
    },
    "brightfield": {
        "description": "Transmitted light compound brightfield microscopy",
        "illumination": "Substage condenser white light",
        "color_channels": 3,
        "optical_physics": "Diffraction halos, refractive index differences, internal transmission",
        "transfer_learning_compatible": True
    },
    "fluorescence": {
        "description": "Epifluorescence microscopy (Nile Red / DAPI staining)",
        "illumination": "UV/Blue excitation filter (450-490 nm), emission longpass",
        "color_channels": 3,
        "optical_physics": "Fluorophore emission, black background, minimal surface texture",
        "transfer_learning_compatible": False
    },
    "sem": {
        "description": "Scanning Electron Microscopy (Secondary Electron Imaging)",
        "illumination": "Focused electron beam in high vacuum",
        "color_channels": 1,
        "optical_physics": "Topographical micro-roughness, zero color/dye information",
        "transfer_learning_compatible": False
    }
}

def register_modality_split(manifest_path: Path) -> Dict[str, Any]:
    """Partitions dataset records by imaging modality to prevent cross-domain contamination."""
    if not manifest_path.exists():
        return {"status": "ERROR", "message": f"Manifest not found: {manifest_path}"}

    with open(manifest_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    records = data.get("records") or data.get("images") or []
    by_modality = {m: [] for m in SUPPORTED_MODALITIES}
    by_modality["unspecified"] = []

    for r in records:
        m = r.get("metadata", {}).get("imaging_modality", "stereomicroscopy").lower()
        if m in by_modality:
            by_modality[m].append(r)
        else:
            by_modality["unspecified"].append(r)

    summary = {
        "total_records": len(records),
        "modality_breakdown": {m: len(by_modality[m]) for m in by_modality},
        "modality_profiles": SUPPORTED_MODALITIES
    }

    MANIFESTS_DIR.mkdir(parents=True, exist_ok=True)
    with open(MODALITY_FILE, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    return summary

if __name__ == "__main__":
    print("[INIT] Microscopy Modality Controller Loaded.")
    print(" Supported Modalities:", list(SUPPORTED_MODALITIES.keys()))
