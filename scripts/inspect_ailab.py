import re
c = open('src/components/AiLab.jsx', encoding='utf-8').read()
print(f"AiLab.jsx length: {len(c)} characters")
keywords = ['class_counts', 'statistics', 'particles', 'handleAnalyze', 'handleDrop', 'fileInput', 'reset', 'export']
for kw in keywords:
    matches = [m.start() for m in re.finditer(re.escape(kw), c)]
    print(f"Keyword '{kw}': {len(matches)} occurrences")
