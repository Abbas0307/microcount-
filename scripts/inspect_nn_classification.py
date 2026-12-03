c = open('backend/main.py', encoding='utf-8').read()
idx = c.find('engine == "neural_network"')
if idx == -1:
    idx = c.find('neural_network')
print(c[idx:idx+2500])
