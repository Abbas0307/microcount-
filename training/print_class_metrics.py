import json

data = json.load(open('data/reports/phase31_scientific_evaluation_results.json', encoding='utf-8'))
for mid, res in data.items():
    print(f"=== {res['name']} ===")
    print("Confusion matrix (GT rows [Fibre, Frag, Film, Pellet] x Pred cols):")
    for row in res['classification']['confusion_matrix']:
        print(" ", row)
    print("Per class metrics:")
    for cname, m in res['per_class'].items():
        print(f"  {cname}: GT={m['gt']}, Pred={m['pred']}, TP={m['tp']}, FP={m['fp']}, FN={m['fn']}, Prec={m['precision']:.4f}, Rec={m['recall']:.4f}")
    print()
