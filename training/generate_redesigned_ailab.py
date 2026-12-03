import re

with open("src/components/AiLab.jsx", "r", encoding="utf-8") as f:
    orig = f.read()

# Verify where lines are
marker_start = "  return (\n    <div\n      id=\"ai-lab-section\""
if marker_start not in orig:
    # try CRLF
    marker_start = "  return (\r\n    <div\r\n      id=\"ai-lab-section\""

marker_end = "      {/* \u2500\u2500\u2500 SECTION E: SYSTEM DIAGNOSTICS & AUDIT TRACEABILITY DRAWER \u2500\u2500\u2500 */}"
if marker_end not in orig:
    # try finding SECTION E
    idx_e = orig.find("SECTION E: SYSTEM DIAGNOSTICS")
    print("Found SECTION E at char index:", idx_e)
    # find comment start before it
    idx_comment = orig.rfind("{/*", 0, idx_e)
    print("Found comment start at:", idx_comment)
else:
    print("Found exact marker_end!")
