import glob
import re

print("=== CHECKING COMPONENT IDS ===")
for f in sorted(glob.glob('src/components/*.jsx')):
    content = open(f, encoding='utf-8').read()
    ids = re.findall(r'id=["\']([^"\']+)["\']', content)
    if ids:
        print(f"{f}: {ids}")

print("\n=== CHECKING NAV LINKS ===")
nav_content = open('src/components/Nav.jsx', encoding='utf-8').read()
hrefs = re.findall(r'href=["\']([^"\']+)["\']', nav_content)
print("Nav hrefs:", hrefs)
