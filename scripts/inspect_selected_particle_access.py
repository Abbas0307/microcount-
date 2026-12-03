import re
c = open('src/components/AiLab.jsx', encoding='utf-8').read()
matches = list(re.finditer(r'selectedParticle\.[a-zA-Z0-9_]+', c))
print(f"Total direct property accesses on selectedParticle: {len(matches)}")
for m in matches[:15]:
    start = max(0, m.start() - 30)
    end = min(len(c), m.end() + 30)
    print("  ", c[start:end].replace('\n', ' '))
