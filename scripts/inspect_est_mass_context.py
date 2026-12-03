c = open('src/components/AiLab.jsx', encoding='utf-8').read()
idx = c.find('EST. MASS')
print(c[idx-200:idx+600].encode('ascii', errors='replace').decode('ascii'))
