c = open('src/components/AiLab.jsx', encoding='utf-8').read()
idx = c.find('feret_px')
while idx != -1:
    print(c[max(0, idx-40):min(len(c), idx+140)].replace('\n', ' '))
    idx = c.find('feret_px', idx + 1)
