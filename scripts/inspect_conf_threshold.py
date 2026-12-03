import re
c = open('src/components/AiLab.jsx', encoding='utf-8').read()
idx = c.find('confidenceThreshold')
while idx != -1:
    print(c[max(0, idx-40):min(len(c), idx+120)].replace('\n', ' '))
    idx = c.find('confidenceThreshold', idx + 1)
