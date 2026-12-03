with open('backend/main.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_lines = []
skip = False
for i, line in enumerate(lines):
    if 2292 <= i <= 2300:
        if '"rejected_candidates"' in line or '"diagnostic_breakdown"' in line:
            continue
    new_lines.append(line)
    if i == 2292:
        new_lines.append('                "diagnostic_breakdown": engine_details.get("diagnostic_breakdown", {}),\n')
        new_lines.append('                "rejected_candidates": engine_details.get("rejected_candidates", []),\n')

with open('backend/main.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)
print('CLEANED LINES SUCCESSFULLY')
