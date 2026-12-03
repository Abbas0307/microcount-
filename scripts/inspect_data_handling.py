c = open('src/components/AiLab.jsx', encoding='utf-8').read()
idx = c.find('const res = await fetch(\'/api/analyze\'')
print(c[idx:idx+3500])
