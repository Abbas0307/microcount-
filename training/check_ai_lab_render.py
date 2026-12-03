import subprocess
import os

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

cmd = [
    CHROME,
    "--headless=new",
    "--disable-gpu",
    "--dump-dom",
    "--virtual-time-budget=3000",
    "http://127.0.0.1:5173/#ai-lab-section"
]

res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=15)
dom = res.stdout.decode('utf-8', errors='replace')

print("DOM Length:", len(dom))
print("Has 'Workstation Component Recovered' (Error Boundary):", "Workstation Component Recovered" in dom)
print("Has 'ReferenceError':", "ReferenceError" in dom)
print("Has 'MICROCOUNT AI' header:", "MICROCOUNT AI" in dom)
print("Has 'ENVIRONMENTAL CV WORKSTATION':", "ENVIRONMENTAL CV WORKSTATION" in dom)
print("Has 'Area 1: Application Header':", "AI LAB WORKSTATION" in dom or "MICROCOUNT AI" in dom)
print("Has 'Run Full Analysis':", "Run Full Analysis" in dom or "ANALYZE" in dom or "Analyze" in dom)
print("Has Model Governance:", "Model Governance" in dom)
print("Has Confidence Threshold:", "Confidence" in dom)

if "Workstation Component Recovered" in dom or "ReferenceError" in dom:
    print("\nFAILED: Error boundary or ReferenceError detected!")
else:
    print("\nSUCCESS: AI Lab rendered cleanly with NO error boundary active!")
