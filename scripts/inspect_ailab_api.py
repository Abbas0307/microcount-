import re
c = open('src/components/AiLab.jsx', encoding='utf-8').read()
matches = list(re.finditer(r'/api/[a-zA-Z0-9_\-]+', c))
for m in matches:
    start = max(0, m.start() - 100)
    end = min(len(c), m.end() + 200)
    print(f"Match at {m.start()}: {m.group(0)}")
    print("--- Context ---")
    print(c[start:end])
    print("===============")
