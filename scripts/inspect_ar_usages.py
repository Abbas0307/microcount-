import re

for filepath in ['backend/measurement.py', 'backend/main.py', 'src/components/AiLab.jsx']:
    content = open(filepath, encoding='utf-8', errors='ignore').read()
    print(f"\n=== {filepath} ===")
    for m in re.finditer(r'aspect_ratio', content):
        start = max(0, m.start() - 50)
        end = min(len(content), m.end() + 70)
        print("  ...", content[start:end].replace('\n', ' '), "...")
