c = open('src/components/AiLab.jsx', encoding='utf-8').read()
idx = c.find('{selectedParticle ? (')
# find the corresponding : (
colon_idx = c.find(') : (', idx)
print(c[colon_idx:colon_idx+500].encode('ascii', errors='replace').decode('ascii'))
