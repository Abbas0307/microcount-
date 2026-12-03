import asyncio
import json
import os
import shutil
import subprocess
import time
import urllib.request
import websockets

CHROME_BIN = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
ARTIFACT_DIR = r"C:\Users\ISMAIL SHERIFF\.gemini\antigravity\brain\fd325afd-09e9-4a09-a959-363569a73f5a"
SCREENSHOTS_DIR = os.path.abspath("screenshots")
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)
os.makedirs(os.path.join(ARTIFACT_DIR, "screenshots"), exist_ok=True)

class CDPClient:
    def __init__(self, ws_url):
        self.ws_url = ws_url
        self.ws = None
        self.msg_id = 0
        self.pending_responses = {}

    async def connect(self):
        self.ws = await websockets.connect(self.ws_url, max_size=100 * 1024 * 1024)
        asyncio.create_task(self._listen())
        await self.send("Runtime.enable")
        await self.send("Page.enable")
        await self.send("DOM.enable")

    async def _listen(self):
        try:
            async for raw in self.ws:
                msg = json.loads(raw)
                if "id" in msg:
                    fut = self.pending_responses.pop(msg["id"], None)
                    if fut and not fut.done():
                        fut.set_result(msg)
        except Exception:
            pass

    async def send(self, method, params=None):
        self.msg_id += 1
        curr_id = self.msg_id
        payload = {"id": curr_id, "method": method, "params": params or {}}
        loop = asyncio.get_running_loop()
        fut = loop.create_future()
        self.pending_responses[curr_id] = fut
        await self.ws.send(json.dumps(payload))
        return await asyncio.wait_for(fut, timeout=25)

    async def evaluate(self, expr):
        res = await self.send("Runtime.evaluate", {"expression": expr, "returnByValue": True, "awaitPromise": True})
        return res.get("result", {}).get("result", {}).get("value")

    async def capture(self, filename):
        res = await self.send("Page.captureScreenshot", {"format": "png"})
        import base64
        data = base64.b64decode(res["result"]["data"])
        local_path = os.path.join(SCREENSHOTS_DIR, filename)
        with open(local_path, "wb") as f:
            f.write(data)
        art_path = os.path.join(ARTIFACT_DIR, "screenshots", filename)
        shutil.copy2(local_path, art_path)
        print(f"Captured: {filename} ({len(data)/1024:.1f} KB)")
        return local_path

async def run_visual_audit():
    print("=== STARTING LIQUID GLASS VISUAL AUDIT & SCREENSHOT CAPTURE ===")
    port = 9225
    proc = subprocess.Popen([
        CHROME_BIN,
        "--headless=new",
        "--disable-gpu",
        f"--remote-debugging-port={port}",
        "--window-size=1600,1050",
        "--no-first-run",
        "--no-default-browser-check",
        "about:blank"
    ])
    await asyncio.sleep(2)

    try:
        res = urllib.request.urlopen(f"http://127.0.0.1:{port}/json")
        targets = json.loads(res.read().decode())
        ws_url = targets[0]["webSocketDebuggerUrl"]
        client = CDPClient(ws_url)
        await client.connect()

        # 1. Homepage & Hero with Navigation
        print("\n1. Navigating to Homepage (Hero & Nav)...")
        await client.send("Page.navigate", {"url": "http://127.0.0.1:5173/#home"})
        await asyncio.sleep(3)
        await client.capture("01_LIQUID_GLASS_HOME_HERO.png")

        # 2. Science Section
        print("\n2. Scrolling to Science Section...")
        await client.send("Page.navigate", {"url": "http://127.0.0.1:5173/#science"})
        await asyncio.sleep(2)
        await client.capture("02_LIQUID_GLASS_SCIENCE_SECTION.png")

        # 3. Specimens Section
        print("\n3. Scrolling to Specimens Section...")
        await client.send("Page.navigate", {"url": "http://127.0.0.1:5173/#specimens"})
        await asyncio.sleep(2)
        await client.capture("03_LIQUID_GLASS_SPECIMENS_SECTION.png")

        # 4. Analytics Section (Dashboard)
        print("\n4. Scrolling to Analytics Dashboard...")
        await client.send("Page.navigate", {"url": "http://127.0.0.1:5173/#analytics"})
        await asyncio.sleep(2)
        await client.capture("04_LIQUID_GLASS_ANALYTICS_DASHBOARD.png")

        # 5. AI Lab Initial Workspace
        print("\n5. Navigating to AI Lab Workspace...")
        await client.send("Page.navigate", {"url": "http://127.0.0.1:5173/#ai-lab-section"})
        await asyncio.sleep(3)
        await client.capture("05_LIQUID_GLASS_AI_LAB_WORKSPACE.png")

        # 6. Click START ANALYSIS in AI Lab
        print("\n6. Triggering Run Full Analysis...")
        await client.evaluate("""
            (() => {
                const buttons = Array.from(document.querySelectorAll('button'));
                const btn = buttons.find(b => b.innerText.includes('START ANALYSIS') || b.innerText.includes('Run Analysis'));
                if (btn) btn.click();
            })()
        """)
        await asyncio.sleep(4)
        await client.capture("06_LIQUID_GLASS_AI_LAB_ANALYZED.png")

        # 7. Select candidate cand_001 for particle inspection
        print("\n7. Inspecting candidate cand_001 (Fibre)...")
        await client.evaluate("""
            (() => {
                const tr = document.querySelector('tr[style*="cursor: pointer"]');
                if (tr) tr.click();
            })()
        """)
        await asyncio.sleep(1)
        await client.capture("07_LIQUID_GLASS_PARTICLE_INSPECTION.png")

        # 8. Open Audit Report Modal
        print("\n8. Opening Audit Report Modal...")
        await client.evaluate("""
            (() => {
                const buttons = Array.from(document.querySelectorAll('button'));
                const btn = buttons.find(b => b.innerText.includes('Audit Report'));
                if (btn) btn.click();
            })()
        """)
        await asyncio.sleep(1.5)
        await client.capture("08_LIQUID_GLASS_AUDIT_REPORT_MODAL.png")

        # Close Modal
        await client.evaluate("""
            (() => {
                const closeBtn = document.querySelector('div[style*="position: fixed"] button');
                if (closeBtn) closeBtn.click();
            })()
        """)
        await asyncio.sleep(0.5)

        # 9. Open Model Governance Modal
        print("\n9. Opening Model Governance Modal...")
        await client.evaluate("""
            (() => {
                const buttons = Array.from(document.querySelectorAll('button'));
                const btn = buttons.find(b => b.innerText.includes('Model Governance'));
                if (btn) btn.click();
            })()
        """)
        await asyncio.sleep(1.5)
        await client.capture("09_LIQUID_GLASS_GOVERNANCE_MODAL.png")

        print("\n=== ALL 9 LIQUID GLASS VISUAL ACCEPTANCE SCREENSHOTS CAPTURED SUCCESSFULLY ===")

    finally:
        proc.kill()

if __name__ == "__main__":
    asyncio.run(run_visual_audit())
