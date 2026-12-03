#!/usr/bin/env python3
"""
MicroCount AI - Model Comparison & Benchmark Suite
Compares candidate models against production baseline on sequestered validation and test sets.
"""

import os
import json
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
REGISTRY_PATH = BASE_DIR / "models" / "model_registry.json"
REPORTS_DIR = BASE_DIR / "data" / "reports"
OUTPUT_DIFF = REPORTS_DIR / "model_comparison.json"

def compare_registered_models():
    if not REGISTRY_PATH.exists():
        print(f"[ERROR] Registry not found at {REGISTRY_PATH}")
        return

    with open(REGISTRY_PATH, "r", encoding="utf-8") as f:
        registry = json.load(f)

    models_dict = registry.get("models", {})
    if isinstance(models_dict, list):
        models_dict = {m.get("id", f"model_{i}"): m for i, m in enumerate(models_dict)}

    active_id = registry.get("active_model", "")

    print(f"\n=========================================================================")
    print(f" MICROCOUNT AI: MODEL REGISTRY & BENCHMARK COMPARISON")
    print(f" Active Production Model: {active_id}")
    print(f" Total Registered Candidates: {len(models_dict)}")
    print(f"=========================================================================\n")

    comparison_results = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "active_model": active_id,
        "models": {}
    }

    print(f"{'Model Key':<32} {'Status':<20} {'mAP@50':<10} {'F1':<10} {'Latency(ms)':<12} {'Resolution':<12}")
    print("-" * 98)

    for m_key, m_val in models_dict.items():
        status = m_val.get("status", "Unknown")
        metrics = m_val.get("metrics", {})
        map50 = metrics.get("mAP50", "N/A")
        f1 = metrics.get("f1_score", "N/A")
        latency = metrics.get("inference_latency_ms", "N/A")
        res = "x".join(map(str, m_val.get("input_resolution", [])))

        is_active = " [ACTIVE]" if m_key == active_id else ""
        display_name = f"{m_key}{is_active}"

        print(f"{display_name:<32} {status:<20} {str(map50):<10} {str(f1):<10} {str(latency):<12} {res:<12}")

        comparison_results["models"][m_key] = {
            "status": status,
            "architecture": m_val.get("architecture"),
            "metrics": metrics,
            "input_resolution": m_val.get("input_resolution"),
            "classes": m_val.get("classes"),
            "is_active": (m_key == active_id)
        }

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_DIFF, "w", encoding="utf-8") as f:
        json.dump(comparison_results, f, indent=2)

    print(f"\n[PASS] Model comparison report saved to {OUTPUT_DIFF}")

if __name__ == "__main__":
    compare_registered_models()
