c = open('src/components/AiLab.jsx', encoding='utf-8').read()
idx = c.find('{selectedParticle.id}')
print(c[max(0, idx-400):min(len(c), idx+1000)].encode('ascii', errors='replace').decode('ascii'))
