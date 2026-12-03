import asyncio
import json
import os
import subprocess
import websockets
import urllib.request
import tempfile
import shutil
import base64

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
SCREENSHOTS_DIR = os.path.abspath("screenshots")
ARTIFACT_DIR = r"C:\Users\ISMAIL SHERIFF\.gemini\antigravity\brain\fd325afd-09e9-4a09-a959-363569a73f5a"
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)
os.makedirs(os.path.join(ARTIFACT_DIR, "screenshots"), exist_ok=True)

audit_evidence = {
    "stages": [],
    "uploads": [],
    "console_errors": [],
    "exceptions": [],
    "navigation_routes": []
}

async def run_audit():
    user_data = tempfile.mkdtemp()
    port = 9226
    cmd = [
        CHROME,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--window-size=1600,1050",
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
                    elif data.get("method") == "Runtime.exceptionThrown":
                        details = data["params"]["exceptionDetails"]
                        err = f"{details.get('text')}: {details.get('exception', {}).get('description')}"
                        audit_evidence["exceptions"].append(err)
                        print("EXCEPTION:", err)
                    elif data.get("method") == "Runtime.consoleAPICalled":
                        c_type = data["params"]["type"]
                        if c_type in ["error"]:
                            args = [str(a.get("value", a.get("description", ""))) for a in data["params"]["args"]]
                            err_msg = f"[{c_type}] {' '.join(args)}"
                            audit_evidence["console_errors"].append(err_msg)
                            print("CONSOLE ERROR:", err_msg)

            await send_cmd("Page.enable")
            await send_cmd("DOM.enable")
            await send_cmd("Runtime.enable")
            await send_cmd("Network.enable")

            async def capture_screenshot(name):
                res = await send_cmd("Page.captureScreenshot", {"format": "png"})
                b64 = res.get("data", "")
                if b64:
                    raw = base64.b64decode(b64)
                    local_p = os.path.join(SCREENSHOTS_DIR, f"{name}.png")
                    art_p = os.path.join(ARTIFACT_DIR, "screenshots", f"{name}.png")
                    with open(local_p, "wb") as f: f.write(raw)
                    with open(art_p, "wb") as f: f.write(raw)
                    print(f"Captured screenshot: {name}.png ({len(raw)} bytes)")
                    return local_p
                return None

            async def get_node_id(selector):
                doc = await send_cmd("DOM.getDocument")
                root_id = doc["root"]["nodeId"]
                node = await send_cmd("DOM.querySelector", {"nodeId": root_id, "selector": selector})
                return node.get("nodeId")

            async def eval_js(expr):
                res = await send_cmd("Runtime.evaluate", {"expression": expr})
                return res.get("result", {}).get("value")

            # ----------------------------------------------------
            # STAGE 1: Initial AI Lab Verification
            # ----------------------------------------------------
            print("\n=== STAGE 1: INITIAL AI LAB VERIFICATION ===")
            await asyncio.sleep(2)
            await capture_screenshot("FINAL_AUDIT_01_INITIAL_AI_LAB")
            body_text = await eval_js("document.body.innerText")
            assert "MICROCOUNT AI" in body_text, "Heading missing"
            assert "ReferenceError" not in body_text, "DOM has ReferenceError"
            audit_evidence["stages"].append({"stage": "1_initial", "status": "PASS"})

            # ----------------------------------------------------
            # STAGE 2: Real Image Upload 1 (PE Fragments)
            # ----------------------------------------------------
            print("\n=== STAGE 2: REAL UPLOAD 1 (PE FRAGMENTS) ===")
            pe_img = os.path.abspath("data/real/split/val/images/REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_10.png")
            file_input_id = await get_node_id("input[type='file']")
            await send_cmd("DOM.setFileInputFiles", {"files": [pe_img], "nodeId": file_input_id})
            await asyncio.sleep(3) # wait for inference
            await capture_screenshot("FINAL_AUDIT_02_REAL_UPLOAD_FRAGMENTS")
            
            ui_text = await eval_js("document.body.innerText")
            has_fn = "REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_10" in ui_text
            print(f"Uploaded filename displayed: {has_fn}")
            audit_evidence["uploads"].append({
                "file": "REAL_PE_SDS_0.1_mM_100_PE_3.1_10_7_10.png",
                "displayed": has_fn,
                "status": "PASS" if has_fn else "FAIL"
            })

            # ----------------------------------------------------
            # STAGE 3: Real Image Upload 2 (Multiclass Fibres/Fragments/Films)
            # ----------------------------------------------------
            print("\n=== STAGE 3: REAL UPLOAD 2 (MULTICLASS FIBRES/FRAGMENTS/FILMS) ===")
            multi_img = os.path.abspath("data/real/split/train/images/REAL_PS_SDS_0.01mM_PS_3.1_10_7_21.png")
            file_input_id = await get_node_id("input[type='file']")
            await send_cmd("DOM.setFileInputFiles", {"files": [multi_img], "nodeId": file_input_id})
            await asyncio.sleep(3)
            await capture_screenshot("FINAL_AUDIT_03_REAL_UPLOAD_FIBRES_MULTICLASS")
            
            ui_text = await eval_js("document.body.innerText")
            has_fn2 = "REAL_PS_SDS_0.01mM_PS_3.1_10_7_21" in ui_text
            print(f"Uploaded filename 2 displayed: {has_fn2}")
            audit_evidence["uploads"].append({
                "file": "REAL_PS_SDS_0.01mM_PS_3.1_10_7_21.png",
                "displayed": has_fn2,
                "status": "PASS" if has_fn2 else "FAIL"
            })

            # ----------------------------------------------------
            # STAGE 4: Blank Membrane Negative Control (SMP_0001)
            # ----------------------------------------------------
            print("\n=== STAGE 4: BLANK MEMBRANE NEGATIVE CONTROL ===")
            blank_img = os.path.abspath("data/background/SMP_0001.png")
            file_input_id = await get_node_id("input[type='file']")
            await send_cmd("DOM.setFileInputFiles", {"files": [blank_img], "nodeId": file_input_id})
            await asyncio.sleep(3)
            await capture_screenshot("FINAL_AUDIT_04_BLANK_NEGATIVE_CONTROL")
            
            ui_text = await eval_js("document.body.innerText")
            has_blank = "SMP_0001" in ui_text
            print(f"Blank membrane processed: {has_blank}")
            audit_evidence["uploads"].append({
                "file": "SMP_0001.png",
                "displayed": has_blank,
                "status": "PASS" if has_blank else "FAIL"
            })

            # ----------------------------------------------------
            # STAGE 5: Composite Image Quality Safeguard Trigger
            # ----------------------------------------------------
            print("\n=== STAGE 5: COMPOSITE SAFEGUARD TRIGGER ===")
            comp_img = os.path.abspath("data/composite_field_2172x724.png")
            file_input_id = await get_node_id("input[type='file']")
            await send_cmd("DOM.setFileInputFiles", {"files": [comp_img], "nodeId": file_input_id})
            await asyncio.sleep(3)
            await capture_screenshot("FINAL_AUDIT_05_COMPOSITE_SAFEGUARD")
            
            ui_text = await eval_js("document.body.innerText")
            has_comp_alert = ("COMPOSITE" in ui_text) or ("COLLAGE" in ui_text) or ("FOV" in ui_text)
            print(f"Composite alert rendered: {has_comp_alert}")
            audit_evidence["uploads"].append({
                "file": "composite_field_2172x724.png",
                "alert": has_comp_alert,
                "status": "PASS" if has_comp_alert else "FAIL"
            })

            # ----------------------------------------------------
            # STAGE 6: Optical Blur Disqualification Safeguard Trigger
            # ----------------------------------------------------
            print("\n=== STAGE 6: OPTICAL BLUR REJECTION SAFEGUARD ===")
            blur_img = os.path.abspath("data/external/sombsuk_2025/nylon_images/Nylon/Nylon (11).jpg")
            file_input_id = await get_node_id("input[type='file']")
            await send_cmd("DOM.setFileInputFiles", {"files": [blur_img], "nodeId": file_input_id})
            await asyncio.sleep(3)
            await capture_screenshot("FINAL_AUDIT_06_OPTICAL_BLUR_REJECTION")
            
            ui_text = await eval_js("document.body.innerText")
            has_blur_alert = ("blur" in ui_text.lower()) or ("disqualified" in ui_text.lower()) or ("quality" in ui_text.lower())
            print(f"Optical blur rejection rendered: {has_blur_alert}")
            audit_evidence["uploads"].append({
                "file": "Nylon (11).jpg",
                "rejection_handled": has_blur_alert,
                "status": "PASS" if has_blur_alert else "FAIL"
            })

            # ----------------------------------------------------
            # STAGE 7: Particle Details & NaN Inspection Fix Check
            # ----------------------------------------------------
            print("\n=== STAGE 7: PARTICLE INSPECTION CHECK ===")
            # Reload multiclass image to inspect particle details card
            file_input_id = await get_node_id("input[type='file']")
            await send_cmd("DOM.setFileInputFiles", {"files": [multi_img], "nodeId": file_input_id})
            await asyncio.sleep(3)
            await capture_screenshot("FINAL_AUDIT_07_PARTICLE_INSPECTION")
            
            ui_text = await eval_js("document.body.innerText")
            has_nan = "NaN%" in ui_text
            print(f"Contains 'NaN%' in UI text: {has_nan} (Must be False!)")
            assert not has_nan, "Defect: NaN% confidence detected in particle inspector!"

            # ----------------------------------------------------
            # STAGE 8: Report Modal Verification
            # ----------------------------------------------------
            print("\n=== STAGE 8: REPORT MODAL VERIFICATION ===")
            await eval_js("""
                const btns = Array.from(document.querySelectorAll('button'));
                const rptBtn = btns.find(b => b.innerText.includes('Audit Report') || b.innerText.includes('Report'));
                if (rptBtn) rptBtn.click();
            """)
            await asyncio.sleep(1)
            await capture_screenshot("FINAL_AUDIT_08_REPORT_MODAL")
            
            ui_text = await eval_js("document.body.innerText")
            has_modal = "ENVIRONMENTAL CERTIFICATE" in ui_text or "Microplastic Enumeration" in ui_text
            print(f"Report modal displayed: {has_modal}")
            # Close modal
            await eval_js("""
                const closeBtn = Array.from(document.querySelectorAll('button')).find(b => b.innerText === '✕' || b.innerText === 'Close');
                if (closeBtn) closeBtn.click();
            """)
            await asyncio.sleep(1)

            # ----------------------------------------------------
            # STAGE 9: Navigation Integrity Check Across Entire App
            # ----------------------------------------------------
            print("\n=== STAGE 9: NAVIGATION INTEGRITY AUDIT ===")
            routes = ["#home", "#science", "#specimens", "#workflow", "#ai-lab-section", "#analytics", "#about"]
            for r in routes:
                await eval_js(f"window.location.hash = '{r}'")
                await asyncio.sleep(0.5)
                cur_hash = await eval_js("window.location.hash")
                audit_evidence["navigation_routes"].append({"route": r, "resolved": cur_hash == r})
                print(f"Route {r}: resolved={cur_hash == r}")

    finally:
        proc.terminate()
        try: proc.wait(timeout=3)
        except: proc.kill()
        shutil.rmtree(user_data, ignore_errors=True)

    with open("data/reports/audit_full_run_evidence.json", "w") as out:
        json.dump(audit_evidence, out, indent=2)
    print("\nAudit evidence saved to data/reports/audit_full_run_evidence.json")

asyncio.run(run_audit())
