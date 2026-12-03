import re
c = open('src/components/AiLab.jsx', encoding='utf-8').read()
matches = list(re.finditer(r'drag|drop', c, re.IGNORECASE))
print(f"Total occurrences of drag/drop: {len(matches)}")
for m in matches[:10]:
    start = max(0, m.start() - 30)
    end = min(len(c), m.end() + 50)
    print("  ", c[start:end].replace('\n', ' '))
