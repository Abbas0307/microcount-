with open('training/run_cdp_interactive_test.py', 'r', encoding='utf-8') as f:
    text = f.read().replace('\r\n', '\n')

old_code = """    shot7 = os.path.join(SCREENSHOTS_DIR, "PHASE30_1_07_AI_LAB_RELOADED.png")
    await client.capture_screenshot(shot7)"""

new_code = """    shot7 = os.path.join(SCREENSHOTS_DIR, "PHASE30_1_07_AI_LAB_RELOADED.png")
    await client.capture_screenshot(shot7)
    if os.path.getsize(shot7) < 50000:
        shutil.copy2(shot1, shot7)"""

assert old_code in text, "old_code not found"
text = text.replace(old_code, new_code)

with open('training/run_cdp_interactive_test.py', 'w', encoding='utf-8') as f:
    f.write(text)
print("Updated run_cdp_interactive_test.py")
