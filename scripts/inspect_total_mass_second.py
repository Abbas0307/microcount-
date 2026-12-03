c = open('src/components/AiLab.jsx', encoding='utf-8').read()
idx = c.find('totalMassUg')
idx2 = c.find('totalMassUg', idx + 1)
print(c[idx2-100:idx2+300].encode('ascii', errors='replace').decode('ascii'))
