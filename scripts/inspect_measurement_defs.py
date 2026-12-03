import re
c = open('backend/measurement.py', encoding='utf-8').read()
for m in re.finditer(r'def\s+([a-zA-Z0-9_]+)', c):
    print(m.group(1))
