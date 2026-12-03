import re
c = open('src/components/AiLab.jsx', encoding='utf-8').read()
for term in ['mass_ug', 'total_estimated_mass_ug', 'totalMass', 'Est. Mass', 'Mass']:
    matches = list(re.finditer(re.escape(term), c))
    print(f"'{term}': {len(matches)} occurrences")
    for m in matches[:3]:
        start = max(0, m.start() - 30)
        end = min(len(c), m.end() + 60)
        print("  ", c[start:end].replace('\n', ' '))
