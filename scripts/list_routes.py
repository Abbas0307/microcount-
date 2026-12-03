import re
import json

c = open('backend/main.py', encoding='utf-8').read()
routes = re.findall(r'@app\.(get|post|put|delete)\(\s*["\']([^"\']+)["\']', c)
print(f"Total routes found: {len(routes)}")
for m, p in routes:
    print(f"  {m.upper():6} {p}")
