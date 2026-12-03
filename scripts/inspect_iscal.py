c = open('src/components/AiLab.jsx', encoding='utf-8').read()
idx = c.find('isCal = Boolean(')
if idx == -1:
    idx = c.find('const isCal')
print(c[idx:idx+800])
