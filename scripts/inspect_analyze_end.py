c = open('backend/main.py', encoding='utf-8').read()
idx = c.find('async def analyze_image_endpoint')
next_def = c.find('\ndef ', idx)
if next_def == -1:
    next_def = c.find('\n@app.', idx + 10)
print(f"Endpoint code length: {next_def - idx}")
# let's look at the end of the endpoint
print(c[next_def-1500:next_def])
