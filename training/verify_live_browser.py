import subprocess
import os
import shutil

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
ARTIFACT_DIR = r"C:\Users\ISMAIL SHERIFF\.gemini\antigravity\brain\fd325afd-09e9-4a09-a959-363569a73f5a"
SCREENSHOTS_DIR = os.path.abspath("screenshots")
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)
os.makedirs(os.path.join(ARTIFACT_DIR, "screenshots"), exist_ok=True)

test_views = [
    {
        "name": "HOME",
        "url": "http://127.0.0.1:5173/#home",
        "file": "PHASE30_HOME_VERIFIED.png",
        "width": 1440,
        "height": 900,
        "expect_text": "MicroCount AI"
    },
    {
        "name": "SCIENCE",
        "url": "http://127.0.0.1:5173/#science",
        "file": "PHASE30_SCIENCE_VERIFIED.png",
        "width": 1440,
        "height": 900,
        "expect_text": "THE SCIENCE"
    },
    {
        "name": "AI_LAB",
        "url": "http://127.0.0.1:5173/#ai-lab-section",
        "file": "PHASE30_AI_LAB_VERIFIED.png",
        "width": 1440,
        "height": 900,
        "expect_text": "MICROCOUNT AI"
    },
    {
        "name": "ANALYTICS",
        "url": "http://127.0.0.1:5173/#analytics",
        "file": "PHASE30_ANALYTICS_VERIFIED.png",
        "width": 1440,
        "height": 900,
        "expect_text": "ANALYTICS"
    },
    {
        "name": "MOBILE",
        "url": "http://127.0.0.1:5173/#home",
        "file": "PHASE30_MOBILE_VERIFIED.png",
        "width": 390,
        "height": 844,
        "expect_text": "MICROCOUNT"
    }
]

print("=== STARTING LIVE BROWSER VERIFICATION ===")
results = []

for v in test_views:
    out_path = os.path.join(SCREENSHOTS_DIR, v["file"])
    artifact_path = os.path.join(ARTIFACT_DIR, "screenshots", v["file"])
    
    # 1. Capture screenshot
    cmd = [
        CHROME,
        "--headless=new",
        "--disable-gpu",
        f"--window-size={v['width']},{v['height']}",
        f"--screenshot={out_path}",
        "--virtual-time-budget=4000",
        v["url"]
    ]
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=20)
    
    # 2. Dump DOM to verify content rendered
    cmd_dom = [
        CHROME,
        "--headless=new",
        "--disable-gpu",
        "--dump-dom",
        "--virtual-time-budget=2000",
        v["url"]
    ]
    p_dom = subprocess.run(cmd_dom, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=15)
    dom_text = p_dom.stdout.decode('utf-8', errors='replace')
    
    success = False
    size_kb = 0
    if os.path.exists(out_path):
        size_kb = os.path.getsize(out_path) / 1024
        shutil.copy2(out_path, artifact_path)
        success = size_kb > 10
    
    has_text = v["expect_text"].lower() in dom_text.lower()
    has_root = '<div id="root"></div>' not in dom_text
    
    results.append({
        "view": v["name"],
        "url": v["url"],
        "file": v["file"],
        "screenshot_success": success,
        "size_kb": size_kb,
        "dom_bytes": len(dom_text),
        "text_matched": has_text,
        "root_rendered": has_root
    })
    
    print(f"[{v['name']}] URL: {v['url']}")
    print(f"  Screenshot: {v['file']} ({size_kb:.1f} KB) - {'OK' if success else 'FAIL'}")
    print(f"  DOM bytes: {len(dom_text)}, Root rendered: {has_root}, Matched '{v['expect_text']}': {has_text}")

print("\n=== SUMMARY ===")
all_passed = all(r["screenshot_success"] and r["root_rendered"] and r["text_matched"] for r in results)
print("All views passed:", all_passed)
