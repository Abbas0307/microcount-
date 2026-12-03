c = open('src/components/AiLab.jsx', encoding='utf-8').read()
idx = c.find('candidateBreakdown = useMemo')
print(c[idx:idx+2500])
