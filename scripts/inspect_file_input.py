import re
c = open('src/components/AiLab.jsx', encoding='utf-8').read()
idx = c.find('type="file"')
if idx == -1:
    idx = c.find("type='file'")
print(c[max(0, idx-200):min(len(c), idx+600)])
