import re
c = open('src/components/AiLab.jsx', encoding='utf-8').read()
for term in ['Fibre', 'Fragment', 'Film', 'Pellet', 'cells.filter']:
    matches = list(re.finditer(re.escape(term), c))
    print(f"'{term}': {len(matches)} occurrences")
    for m in matches[:5]:
        start = max(0, m.start() - 50)
        end = min(len(c), m.end() + 70)
        print("  ", c[start:end].replace('\n', ' '))
