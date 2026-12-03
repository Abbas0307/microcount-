import re
c = open('src/components/AiLab.jsx', encoding='utf-8').read()
for term in ['selectedParticle.conf', 'selectedParticle.confidence']:
    matches = list(re.finditer(re.escape(term), c))
    print(f"'{term}': {len(matches)} occurrences")
