import urllib.request

for sid in ['sample-pe-field1', 'sample-pe-field2', 'sample-synthetic-smp02', 'sample-blank-control', 'sample-composite-demo']:
    try:
        resp = urllib.request.urlopen(f"http://localhost:8000/api/sample-image/{sid}")
        data = resp.read()
        print(f"[{sid}] OK: {len(data)} bytes")
    except Exception as e:
        print(f"[{sid}] FAIL:", e)
