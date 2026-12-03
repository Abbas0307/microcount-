c = open('backend/main.py', encoding='utf-8').read()
idx = c.find('def detect_particles_yolo')
print(c[idx:idx+2500])
