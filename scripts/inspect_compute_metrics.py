c = open('backend/measurement.py', encoding='utf-8').read()
idx = c.find('def compute_particle_metrics')
if idx == -1:
    idx = c.find('compute_particle')
print(c[idx:idx+1500])
