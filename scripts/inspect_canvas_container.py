c = open('src/components/AiLab.jsx', encoding='utf-8').read()
idx = c.find('ref={canvasRef}')
print(c[idx-300:idx+300].encode('ascii', errors='replace').decode('ascii'))
