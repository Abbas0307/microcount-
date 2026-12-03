c = open('src/components/AiLab.jsx', encoding='utf-8').read()
idx = c.find('totalMassUg.toFixed(3)')
print(c[idx-300:idx+400].encode('ascii', errors='replace').decode('ascii'))
