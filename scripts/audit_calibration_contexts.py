import re

for filepath in ['backend/main.py', 'backend/measurement.py', 'src/components/AiLab.jsx']:
    content = open(filepath, encoding='utf-8', errors='ignore').read()
    print(f"\n=== {filepath} ===")
    for m in re.finditer(r'1\.85', content):
        start = max(0, m.start() - 60)
        end = min(len(content), m.end() + 80)
        print("  ...", content[start:end].replace('\n', ' '), "...")
