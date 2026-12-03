c = open('src/components/AiLab.jsx', encoding='utf-8').read()
idx = c.find('circularity: p.pixels?.circularity')
print(repr(c[idx-50:idx+150]))
