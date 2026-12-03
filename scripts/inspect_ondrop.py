import re
c = open('src/components/AiLab.jsx', encoding='utf-8').read()
matches = list(re.finditer(r'onDrop', c))
print(f"Total occurrences of onDrop: {len(matches)}")
for i, m in enumerate(matches):
    start = max(0, m.start() - 50)
    end = min(len(c), m.end() + 100)
    print(f"[{i}] {c[start:end].strip()}")
