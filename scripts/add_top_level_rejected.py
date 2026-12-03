with open('backend/main.py', 'r', encoding='utf-8') as f:
    text = f.read()

target = '"diagnostic_breakdown": engine_details.get("diagnostic_breakdown",'
assert target in text

new_text = text.replace(target, '"rejected_candidates": engine_details.get("rejected_candidates", []),\n        ' + target)

with open('backend/main.py', 'w', encoding='utf-8') as f:
    f.write(new_text)

print('Added top-level rejected_candidates to result')
