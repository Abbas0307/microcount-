import urllib.request
import json

resp = urllib.request.urlopen("http://localhost:8000/api/samples")
data = json.loads(resp.read().decode("utf-8"))
print("Type:", type(data))
print("Data:", data)
