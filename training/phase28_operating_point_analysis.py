"""
MicroCount AI — Phase 28 Validation Operating Point Generator
Computes trade-off curves: Precision, Recall, F1, Count MAE, False Positives/Image, Blank Control FPs.
Identifies:
1. High-Precision Certified Mode (Zero blank FPs, minimal MAE)
2. Balanced Scientific Screening Mode (Optimal F1)
3. High-Recall Metrology Screening Mode (Maximized small-particle recall for human-in-the-loop review)
"""

import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = DATA_DIR / "reports" / "phase28_accuracy_optimization"
BASE_JSON = REPORTS_DIR / "phase28_validation_baseline_results.json"

with open(BASE_JSON, "r", encoding="utf-8") as f:
    results = json.load(f)

tradeoffs = {}

for m_id, m_data in results.items():
    m_name = m_data["model_info"]["name"]
    sweep = m_data["confidence_sweep"]
    
    table = []
    best_f1 = -1.0
    best_f1_conf = None
    zero_blank_conf = None
    
    for conf, res in sweep.items():
        c_val = float(conf)
        f1 = res["f1"]
        blank_fp = res["total_blank_fps"]
        if f1 > best_f1:
            best_f1 = f1
            best_f1_conf = c_val
        if blank_fp == 0 and zero_blank_conf is None:
            zero_blank_conf = c_val
            
        table.append({
            "confidence": c_val,
            "tp": res["tp"],
            "fp": res["fp"],
            "fn": res["fn"],
            "precision": res["precision"],
            "recall": res["recall"],
            "f1": res["f1"],
            "small_recall": res["small_recall"],
            "blank_fps": blank_fp,
            "count_mae": res["count_mae"],
            "count_rmse": res["count_rmse"],
            "signed_bias": res["signed_bias"]
        })
        
    tradeoffs[m_id] = {
        "model_name": m_name,
        "operating_points": table,
        "best_f1_operating_point": {
            "conf": best_f1_conf,
            "f1": best_f1
        },
        "zero_blank_fp_threshold": zero_blank_conf
    }

out_file = REPORTS_DIR / "phase28_operating_point_tradeoffs.json"
with open(out_file, "w", encoding="utf-8") as f:
    json.dump(tradeoffs, f, indent=2)

print(f"Generated operating points in {out_file}")
