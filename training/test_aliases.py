import urllib.request

for sid in ['sample-synthetic-field', 'sample-negative-blank', 'sample-composite-collage']:
    try:
        resp = urllib.request.urlopen(f"http://localhost:8000/api/sample-image/{sid}")
        data = resp.read()
        print(f"[{sid}] OK: {len(data)} bytes")
    except Exception as e:
        print(f"[{sid}] FAIL:", e)
