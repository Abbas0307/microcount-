with open('backend/main.py', 'r', encoding='utf-8') as f:
    text = f.read()

target = '"diagnostic_breakdown": engine_details.get("diagnostic_breakdown",'
assert target in text, 'Target not found'

idx = text.find(target)
brace_idx = text.find('}),', idx)
end_idx = brace_idx + 3

insert_text = '\n        "rejected_candidates": engine_details.get("rejected_candidates", []),'
new_text = text[:end_idx] + insert_text + text[end_idx:]

with open('backend/main.py', 'w', encoding='utf-8') as f:
    f.write(new_text)

print('Successfully added rejected_candidates to endpoint result')
