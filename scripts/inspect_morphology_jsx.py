import re
c = open('src/components/AiLab.jsx', encoding='utf-8').read()
# Let's search where candidateBreakdown.morphology is displayed
idx = c.find('candidateBreakdown.morphology')
if idx == -1:
    idx = c.find('morphology')
print(f"Morphology in JSX:")
while idx != -1:
    print(c[max(0, idx-50):min(len(c), idx+150)].replace('\n', ' '))
    idx = c.find('morphology', idx + 1)
