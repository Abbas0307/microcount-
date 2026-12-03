c = open('src/components/AiLab.jsx', encoding='utf-8').read()
idx = c.find('const handleFileUpload =')
if idx == -1:
    idx = c.find('function handleFileUpload')
print(c[idx:idx+2500])
