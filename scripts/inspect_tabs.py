import re
c = open('src/components/AiLab.jsx', encoding='utf-8').read()
# Let's search for tabs or sections
matches = list(re.finditer(r'activeTab|activeView|currentTab|sidebarTab', c))
print(f"Tab state occurrences: {len(matches)}")
for m in matches[:10]:
    print(c[max(0, m.start()-20):min(len(c), m.end()+40)].replace('\n', ' '))
