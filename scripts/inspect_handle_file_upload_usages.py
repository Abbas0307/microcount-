import re
c = open('src/components/AiLab.jsx', encoding='utf-8').read()
matches = list(re.finditer(r'handleFileUpload', c))
print(f"Total occurrences of handleFileUpload: {len(matches)}")
for i, m in enumerate(matches):
    start = max(0, m.start() - 40)
    end = min(len(c), m.end() + 60)
    print(f"[{i}] {c[start:end].strip()}")
