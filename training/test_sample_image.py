import urllib.request

try:
    resp = urllib.request.urlopen("http://localhost:8000/api/sample-image/sample-pe-field1")
    data = resp.read()
    print(f"sample-pe-field1 fetched successfully! Size: {len(data)} bytes, Content-Type: {resp.headers.get('Content-Type')}")
except Exception as e:
    print("Error fetching sample image:", e)
