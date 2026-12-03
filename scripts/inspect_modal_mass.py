c = open('src/components/AiLab.jsx', encoding='utf-8').read()
idx = c.find('ESTIMATED MASS')
if idx == -1:
    idx = c.find('totalMassUg')
print(c[idx-100:idx+400].encode('ascii', errors='replace').decode('ascii'))
