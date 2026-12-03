c = open('backend/measurement.py', encoding='utf-8').read()
idx = c.find('vol_um3 = float')
print(c[idx:idx+1500])
