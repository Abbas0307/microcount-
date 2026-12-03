c = open('backend/measurement.py', encoding='utf-8').read()
idx = c.find('def aggregate_statistics')
if idx != -1:
    print(c[idx:idx+1500])
