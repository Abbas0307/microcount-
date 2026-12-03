c = open('src/components/AiLab.jsx', encoding='utf-8').read()
idx = c.find('showReportModal && (')
print(c[idx:idx+1500].encode('ascii', errors='replace').decode('ascii'))
