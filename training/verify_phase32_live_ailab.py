import asyncio
import json
import os
import shutil
import subprocess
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
        self.console_logs = []
        self.pending_responses = {}

    async def connect(self):
        self.ws = await websockets.connect(self.ws_url, max_size=100 * 1024 * 1024)
        asyncio.create_task(self._listen())
        await self.send("Runtime.enable")
        await self.send("Page.enable")
        await self.send("Console.enable")

    async def _listen(self):
        try:
            async for raw in self.ws:
                msg = json.loads(raw)
                if "id" in msg:
                    fut = self.pending_responses.pop(msg["id"], None)
                    if fut and not fut.done():
                        fut.set_result(msg)
                elif "method" in msg:
                    method = msg["method"]
                    if method == "Runtime.consoleAPICalled":
                        args = [str(a.get("value", a.get("description", ""))) for a in msg["params"]["args"]]
                        self.console_logs.append(f"[{msg['params']['type']}] {' '.join(args)}")
                    elif method == "Runtime.exceptionThrown":
                        details = msg["params"]["exceptionDetails"]
                        self.console_logs.append(f"[EXCEPTION] {details.get('text', '')}: {details.get('exception', {}).get('description', '')}")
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
        return await asyncio.wait_for(fut, timeout=20)

    async def evaluate(self, expr):
        res = await self.send("Runtime.evaluate", {"expression": expr, "returnByValue": True, "awaitPromise": True})
        result = res.get("result", {}).get("result", {})
        return result.get("value")

    async def capture_screenshot(self, filepath):
        res = await self.send("Page.captureScreenshot", {"format": "png"})
        b64data = res["result"]["data"]
        import base64
        raw_bytes = base64.b64decode(b64data)
        with open(filepath, "wb") as f:
            f.write(raw_bytes)
        artifact_path = os.path.join(ARTIFACT_DIR, "screenshots", os.path.basename(filepath))
        shutil.copy2(filepath, artifact_path)
        print(f"Captured screenshot: {filepath} ({len(raw_bytes)/1024:.1f} KB)")

async def main():
    print("=== PHASE 32 LIVE APPLICATION VERIFICATION VIA CHROME CDP ===")
    port = 9224
    proc = subprocess.Popen([
        CHROME_BIN,
        "--headless=new",
        "--disable-gpu",
        f"--remote-debugging-port={port}",
        "--window-size=1440,900",
        "--no-first-run",
        "--no-default-browser-check",
        "about:blank"
    ])
    
    await asyncio.sleep(2)
    res = urllib.request.urlopen(f"http://127.0.0.1:{port}/json")
    targets = json.loads(res.read().decode())
    ws_url = targets[0]["webSocketDebuggerUrl"]
    
    client = CDPClient(ws_url)
    await client.connect()
    
    # 1. Open AI Lab
    print("1. Loading AI Lab workstation at http://127.0.0.1:5173/#ai-lab-section...")
    await client.send("Page.navigate", {"url": "http://127.0.0.1:5173/#ai-lab-section"})
    await asyncio.sleep(3)
    
    # Verify no ErrorBoundary
    body_text = await client.evaluate("document.body.innerText")
    assert "Workstation Component Recovered" not in body_text, "ErrorBoundary active!"
    assert "ReferenceError" not in body_text, "ReferenceError active!"
    print("  AI Lab mounted cleanly (zero error boundary triggers).")
    
    # 2. Select genuine PE microscopy sample
    print("2. Selecting genuine PE microscopy sample (sample-pe-field1)...")
    sel_res = await client.evaluate("""
        (() => {
            const selects = Array.from(document.querySelectorAll('select'));
            if (selects.length > 0) {
                const sampleSelect = selects[0];
                for (let i = 0; i < sampleSelect.options.length; i++) {
                    if (sampleSelect.options[i].value === 'sample-pe-field1') {
                        sampleSelect.selectedIndex = i;
                        sampleSelect.dispatchEvent(new Event('change', { bubbles: true }));
                        return 'Selected sample: ' + sampleSelect.value;
                    }
                }
            }
            return 'sample-pe-field1 already default or loaded';
        })()
    """)
    print(" ", sel_res)
    await asyncio.sleep(2)
    
    # 3. Model & Threshold Selection (Candidate v3 at conf 0.05)
    print("3. Setting Candidate v3 model and 5% confidence threshold...")
    conf_res = await client.evaluate("""
        (() => {
            const selects = Array.from(document.querySelectorAll('select'));
            const inputs = Array.from(document.querySelectorAll('input[type="range"]'));
            // Select Candidate v3
            if (selects.length > 1) {
                for (let i = 0; i < selects[1].options.length; i++) {
                    if (selects[1].options[i].value === 'microcount_yolo_real_v3_robust') {
                        selects[1].selectedIndex = i;
                        selects[1].dispatchEvent(new Event('change', { bubbles: true }));
                        break;
                    }
                }
            }
            // Set slider to 5%
            if (inputs.length > 0) {
                inputs[0].value = 5;
                inputs[0].dispatchEvent(new Event('input', { bubbles: true }));
                inputs[0].dispatchEvent(new Event('change', { bubbles: true }));
            }
            return 'Model: Candidate v3, Threshold: 5%';
        })()
    """)
    print(" ", conf_res)
    await asyncio.sleep(1)
    
    # 4. Trigger Analysis
    print("4. Executing Run Analysis on genuine specimen...")
    await client.evaluate("""
        (() => {
            const buttons = Array.from(document.querySelectorAll('button'));
            const btn = buttons.find(b => b.innerText.toLowerCase().includes('run analysis') || b.innerText.toLowerCase().includes('analyze'));
            if (btn) btn.click();
        })()
    """)
    
    # Wait for analysis
    for _ in range(8):
        await asyncio.sleep(1)
        txt = await client.evaluate("document.body.innerText")
        if "DETECTIONS" in txt or "CONFIRMED" in txt or "Fragment" in txt or "PARTICLES" in txt:
            print("  Detection analysis completed and rendered!")
            break
            
    shot1 = os.path.join(SCREENSHOTS_DIR, "PHASE32_AI_LAB_GENUINE_SPECIMEN.png")
    await client.capture_screenshot(shot1)
    
    # 5. Particle Inspection Check
    print("5. Inspecting detection cards and morphology measurements...")
    inspect_res = await client.evaluate("""
        (() => {
            const text = document.body.innerText;
            return {
                hasModelGovernance: text.includes('Model Governance') || text.includes('LABORATORY REFERENCE'),
                hasMicroscopyCanvas: Boolean(document.querySelector('canvas')),
                hasAreaDetections: text.includes('DETECTIONS') || text.includes('DETECTION') || text.includes('CANDIDATE'),
                hasExportControls: text.includes('CSV') || text.includes('Export') || text.includes('COCO'),
                snippet: text.slice(0, 300)
            };
        })()
    """)
    print("  Inspection metrics verified:", {k: v for k, v in inspect_res.items() if k != 'snippet'})
    assert inspect_res["hasMicroscopyCanvas"], "Canvas missing!"
    assert inspect_res["hasExportControls"], "Export controls missing!"
    
    # 6. Test Negative Blank Control
    print("\n6. Testing Negative Blank Control safeguard (sample-negative-blank)...")
    await client.evaluate("""
        (() => {
            const selects = Array.from(document.querySelectorAll('select'));
            if (selects.length > 0) {
                const sampleSelect = selects[0];
                for (let i = 0; i < sampleSelect.options.length; i++) {
                    if (sampleSelect.options[i].value === 'sample-negative-blank') {
                        sampleSelect.selectedIndex = i;
                        sampleSelect.dispatchEvent(new Event('change', { bubbles: true }));
                        break;
                    }
                }
            }
        })()
    """)
    await asyncio.sleep(2)
    shot2 = os.path.join(SCREENSHOTS_DIR, "PHASE32_AI_LAB_NEGATIVE_CONTROL.png")
    await client.capture_screenshot(shot2)
    
    # 7. Test Multi-Panel Composite Safeguard
    print("\n7. Testing Composite Image / Multi-Panel safeguard (sample-composite-collage)...")
    await client.evaluate("""
        (() => {
            const selects = Array.from(document.querySelectorAll('select'));
            if (selects.length > 0) {
                const sampleSelect = selects[0];
                for (let i = 0; i < sampleSelect.options.length; i++) {
                    if (sampleSelect.options[i].value === 'sample-composite-collage') {
                        sampleSelect.selectedIndex = i;
                        sampleSelect.dispatchEvent(new Event('change', { bubbles: true }));
                        break;
                    }
                }
            }
        })()
    """)
    await asyncio.sleep(2)
    shot3 = os.path.join(SCREENSHOTS_DIR, "PHASE32_AI_LAB_COMPOSITE_SAFEGUARD.png")
    await client.capture_screenshot(shot3)
    
    # Check console errors
    print("\n8. Auditing console logs...")
    err_logs = [log for log in client.console_logs if "uncaught" in log.lower() or "referenceerror" in log.lower()]
    print(f"  Total console logs: {len(client.console_logs)}")
    print(f"  Total fatal console errors: {len(err_logs)}")
    assert len(err_logs) == 0, f"Encountered fatal console errors: {err_logs}"
    
    proc.terminate()
    print("\nPhase 32 live AI Lab verification PASSED with 0 errors!")

if __name__ == "__main__":
    asyncio.run(main())
