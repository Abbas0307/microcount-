c = open('src/components/AiLab.jsx', encoding='utf-8').read()
idx = c.find('cells: (analysisResult.particles || []).map')
print(c[idx+600:idx+1500].encode('ascii', errors='replace').decode('ascii'))
