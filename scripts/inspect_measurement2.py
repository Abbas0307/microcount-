c = open('backend/measurement.py', encoding='utf-8').read()
idx = c.find('def aggregate_statistics')
print(c[idx+800:idx+2500])
