import json

with open('data/reports/phase28_accuracy_optimization/phase28_validation_baseline_results.json', 'r') as f:
    data = json.load(f)

targets = [
    ('1. Synthetic Baseline v1', data['production_baseline']['operating_point'], 0.25),
    ('2. Candidate v3', data['candidate_v3']['confidence_sweep']['0.05'], 0.05),
    ('3. Model B', data['model_b']['confidence_sweep']['0.01'], 0.01),
    ('4. YOLO11n-P2 GPU', data['p2_gpu']['confidence_sweep']['0.2'], 0.20),
    ('5. YOLO11n-P2 GPU', data['p2_gpu']['confidence_sweep']['0.05'], 0.05),
]

print("=" * 80)
print("PHASE 28.1 NUMERICAL RECONCILIATION OF 5 OPERATING POINTS")
print("=" * 80)

for name, s, conf in targets:
    tp = s['tp']
    fp = s['fp']
    fn = s['fn']
    gt = tp + fn
    preds = tp + fp
    prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) > 0 else 0.0
    agg_bias = (preds - gt) / 21.0
    
    print(f"\n{name} @ Conf = {conf}:")
    print(f"  TP: {tp}, FP: {fp}, FN: {fn}")
    print(f"  Total Predictions: {preds}, Total GT: {gt}")
    print(f"  Precision: {prec*100:.2f}% (Stored: {s['precision']*100:.2f}%)")
    print(f"  Recall:    {rec*100:.2f}% (Stored: {s['recall']*100:.2f}%)")
    print(f"  F1 Score:  {f1:.4f} (Stored: {s['f1']:.4f})")
    print(f"  Small Rec: {s['small_recall']*100:.2f}%")
    print(f"  Blank FPs: {s['total_blank_fps']}")
    print(f"  Count MAE: {s['count_mae']}")
    print(f"  Count RMSE: {s['count_rmse']}")
    print(f"  Signed Bias: {s['signed_bias']} (Mathematical Aggregate: {agg_bias:+.2f})")

print("\n" + "=" * 80)
