c = open('backend/main.py', encoding='utf-8').read()
idx = c.find('async def analyze_image_endpoint')
next_app = c.find('\n@app.', idx + 20)
endpoint_code = c[idx:next_app]

stats_idx = endpoint_code.find('statistics =')
if stats_idx != -1:
    print(endpoint_code[stats_idx:stats_idx+1000])
