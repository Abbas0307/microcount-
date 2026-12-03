c = open('src/components/AiLab.jsx', encoding='utf-8').read()
idx = c.find('const handleExportCsv =')
print(c[idx:idx+800].encode('ascii', errors='replace').decode('ascii'))
