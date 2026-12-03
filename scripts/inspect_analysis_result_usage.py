import re
c = open('src/components/AiLab.jsx', encoding='utf-8').read()
matches = list(re.finditer(r'analysisResult', c))
print(f"Total occurrences of analysisResult: {len(matches)}")
for i, m in enumerate(matches):
    start = max(0, m.start() - 60)
    end = min(len(c), m.end() + 100)
    print(f"[{i}] at {m.start()}: {c[start:end].strip()}")
