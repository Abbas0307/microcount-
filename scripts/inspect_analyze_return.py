c = open('backend/main.py', encoding='utf-8').read()
idx = c.find('/api/analyze')
if idx != -1:
    # let's find the return statement of analyze_image_endpoint
    ret_idx = c.find('return {', idx)
    print("Analyze return structure:")
    print(c[ret_idx:ret_idx+1200])
