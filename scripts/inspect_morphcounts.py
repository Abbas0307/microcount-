c = open('src/components/AiLab.jsx', encoding='utf-8').read()
idx = c.find('const morphCounts =')
if idx != -1:
    print(c[idx-200:idx+1500])
