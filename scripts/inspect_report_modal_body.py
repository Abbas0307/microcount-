c = open('src/components/AiLab.jsx', encoding='utf-8').read()
idx = c.find('showReportModal && (')
print(c[idx+1500:idx+3500].encode('ascii', errors='replace').decode('ascii'))
