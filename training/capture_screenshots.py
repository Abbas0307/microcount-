import subprocess
import os
import time

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
os.makedirs("screenshots", exist_ok=True)

routes = [
    ("http://127.0.0.1:5173/#home", "screenshots/PHASE30_HOME_VERIFIED.png", "1440,900"),
    ("http://127.0.0.1:5173/#science", "screenshots/PHASE30_SCIENCE_VERIFIED.png", "1440,900"),
    ("http://127.0.0.1:5173/#analytics", "screenshots/PHASE30_ANALYTICS_VERIFIED.png", "1440,900"),
    ("http://127.0.0.1:5173/", "screenshots/PHASE30_MOBILE_VERIFIED.png", "390,844"),
]

for url, out_path, window_size in routes:
    cmd = [
        CHROME_PATH,
        "--headless=new",
        "--disable-gpu",
        f"--window-size={window_size}",
        f"--screenshot={out_path}",
        "--virtual-time-budget=3000",
        url
    ]
    print(f"Capturing {url} -> {out_path} at size {window_size}...")
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
    if os.path.exists(out_path):
        size_kb = os.path.getsize(out_path) / 1024
        print(f"  SUCCESS: {out_path} created ({size_kb:.1f} KB)")
    else:
        print(f"  FAILED to create {out_path}: {res.stderr}")

print("Screenshot capture pass complete.")
