import re
c = open('src/components/AiLab.jsx', encoding='utf-8').read()
matches = list(re.finditer(r'export|report|download', c, re.IGNORECASE))
print(f"Total export/report/download matches: {len(matches)}")
for m in matches:
    start = max(0, m.start() - 30)
    end = min(len(c), m.end() + 50)
    snippet = c[start:end].replace('\n', ' ')
    if any(k in snippet.lower() for k in ['btn', 'button', 'handle', 'onclick', 'pdf', 'csv', 'json']):
        print("  ", snippet)
