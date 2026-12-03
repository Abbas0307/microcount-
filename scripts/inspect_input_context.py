c = open('src/components/AiLab.jsx', encoding='utf-8').read()
idx = c.find('ref={fileInputRef}')
print(c[idx-300:idx+600].encode('ascii', errors='replace').decode('ascii'))
