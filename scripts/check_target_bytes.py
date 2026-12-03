c = open('src/components/AiLab.jsx', 'rb').read()
idx = c.find(b'circularity: p.pixels?.circularity')
print(repr(c[idx-50:idx+150]))
