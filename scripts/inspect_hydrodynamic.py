import re
c = open('src/components/AiLab.jsx', encoding='utf-8').read()
matches = list(re.finditer(r'Hydrodynamic', c, re.IGNORECASE))
print(f"Hydrodynamic occurrences: {len(matches)}")
for m in matches:
    print(c[max(0, m.start()-40):min(len(c), m.end()+60)].replace('\n', ' '))
