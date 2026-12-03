c = open('src/components/AiLab.jsx', encoding='utf-8').read()
idx = c.find('const handleFileUpload =')
print(c[idx:idx+800])
