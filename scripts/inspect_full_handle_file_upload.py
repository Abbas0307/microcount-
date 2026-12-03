c = open('src/components/AiLab.jsx', encoding='utf-8').read()
idx = c.find('const handleFileUpload =')
end_idx = c.find('const reAnalyzeWithEngine =', idx)
print(c[idx:end_idx].encode('ascii', errors='replace').decode('ascii'))
