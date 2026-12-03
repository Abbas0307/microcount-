c = open('backend/measurement.py', encoding='utf-8').read()
idx = c.find('MEAN_POLYMER_DENSITY')
print(c[max(0, idx-100):min(len(c), idx+400)])
