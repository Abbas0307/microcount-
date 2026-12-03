c = open('backend/measurement.py', encoding='utf-8').read()
idx = c.find('def compute_morphometrics')
print(c[idx:idx+2500])
