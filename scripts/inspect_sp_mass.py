c = open('src/components/AiLab.jsx', encoding='utf-8').read()
idx = c.find('selectedParticle.mass_ug')
if idx != -1:
    print(c[idx-100:idx+300].encode('ascii', errors='replace').decode('ascii'))
else:
    print("selectedParticle.mass_ug not found")
