import asyncio
import json
import os
import subprocess
import websockets
import urllib.request
import tempfile
import shutil

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
TEST_IMG = os.path.abspath("data/real/split/val/images/REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_10.png")

async def test_upload():
    user_data = tempfile.mkdtemp()
    port = 9225
    cmd = [
        CHROME,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        f"--remote-debugging-port={port}",
        f"--user-data-dir={user_data}",
        "http://127.0.0.1:5173/#ai-lab-section"
    ]
    proc = subprocess.Popen(cmd)
    try:
        await asyncio.sleep(2)
        resp = urllib.request.urlopen(f"http://127.0.0.1:{port}/json").read().decode()
        tabs = json.loads(resp)
        ws_url = tabs[0]["webSocketDebuggerUrl"]
        
        async with websockets.connect(ws_url, max_size=100*1024*1024) as ws:
            msg_id = 1
            async def send_cmd(method, params=None):
                nonlocal msg_id
                cid = msg_id
                msg_id += 1
                await ws.send(json.dumps({"id": cid, "method": method, "params": params or {}}))
                while True:
                    raw = await ws.recv()
                    data = json.loads(raw)
                    if data.get("id") == cid:
                        return data.get("result", {})

            await send_cmd("Page.enable")
            await send_cmd("DOM.enable")
            await send_cmd("Runtime.enable")
            await send_cmd("Network.enable")

            network_requests = []
            console_logs = []

            # Wait for page ready
            await asyncio.sleep(2)

            # Find file input
            doc = await send_cmd("DOM.getDocument")
            root_id = doc["root"]["nodeId"]
            file_input = await send_cmd("DOM.querySelector", {"nodeId": root_id, "selector": "input[type='file']"})
            node_id = file_input.get("nodeId")
            print("Found input[type='file'] nodeId:", node_id)

            if node_id:
                # Dispatch file to input
                print(f"Setting file to input: {TEST_IMG}")
                await send_cmd("DOM.setFileInputFiles", {
                    "files": [TEST_IMG],
                    "nodeId": node_id
                })
                # wait 3 seconds for processing
                await asyncio.sleep(3)

            # Evaluate UI state
            eval_res = await send_cmd("Runtime.evaluate", {
                "expression": "document.body.innerText"
            })
            text = eval_res.get("result", {}).get("value", "")
            print("Page contains filename:", os.path.basename(TEST_IMG) in text)
            snippets = [line.encode('ascii', errors='replace').decode('ascii') for line in text.split('\n') if 'REAL_PE' in line]
            print("Snippet containing REAL_PE:", snippets)

    finally:
        proc.terminate()
        try: proc.wait(timeout=3)
        except: proc.kill()
        shutil.rmtree(user_data, ignore_errors=True)

asyncio.run(test_upload())
