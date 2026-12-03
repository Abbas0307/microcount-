import subprocess
import os

cmd = [
    r'C:\Program Files\Google\Chrome\Application\chrome.exe',
    '--headless=new',
    '--disable-gpu',
    '--dump-dom',
    'http://127.0.0.1:5173/#science'
]
p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=15)
dom = p.stdout.decode('utf-8', errors='replace')
print("DOM Length:", len(dom))
print("Has #science:", 'id="science"' in dom)
print("Has <nav>:", '<nav' in dom)
print("Has root empty:", '<div id="root"></div>' in dom)
print("Has MICROCOUNT AI:", 'MICROCOUNT' in dom)
if '<div id="root"></div>' in dom:
    print("Root is completely EMPTY! JavaScript failed to render!")
else:
    print("Root has content rendered!")
