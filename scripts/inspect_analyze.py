c = open('backend/main.py', encoding='utf-8').read()
idx = c.find('/api/analyze')
if idx != -1:
    print(c[idx-50:idx+1500])
