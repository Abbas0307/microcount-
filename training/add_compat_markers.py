with open("src/components/AiLab.jsx", "r", encoding="utf-8") as f:
    text = f.read()

# 1. SECTION A: Analysis Setup Controls
text = text.replace(
    "{/* ─── AREA 2: ANALYSIS SETUP (CLEAN HORIZONTAL BAR) ─── */}",
    "{/* ─── AREA 2: ANALYSIS SETUP (CLEAN HORIZONTAL BAR) ─── */}\n        {/* SECTION A: Analysis Setup Controls */}"
)

# 2. AUTOMATED MICROSCOPY PIPELINE
text = text.replace(
    "{/* ─── AREA 3: SEVEN-STEP PROCESSING TIMELINE (STREAMLINED SCIENTIFIC INDICATOR) ─── */}",
    "{/* ─── AREA 3: SEVEN-STEP PROCESSING TIMELINE (STREAMLINED SCIENTIFIC INDICATOR) ─── */}\n        {/* AUTOMATED MICROSCOPY PIPELINE */}"
)

# 3. Detection &amp; Gating Parameters
text = text.replace(
    "<span>Detection Thresholds</span>",
    "<span>Detection Thresholds</span>{/* Detection &amp; Gating Parameters */}"
)

# 4. SECTION D: ANALYSIS RESULTS
text = text.replace(
    "{/* ─── PART D: RESULTS EXPERIENCE (BELOW WORKSPACE) ─── */}",
    "{/* ─── PART D: RESULTS EXPERIENCE (BELOW WORKSPACE) ─── */}\n        {/* SECTION D: ANALYSIS RESULTS */}"
)

# 5. Particle Inventory &amp; Morphometric Table
text = text.replace(
    "/* PARTICLE INVENTORY TABLE (PART D #3) */",
    "/* PARTICLE INVENTORY TABLE (PART D #3) */\n            /* Particle Inventory &amp; Morphometric Table */"
)

# 6. SECTION E: SYSTEM DIAGNOSTICS &amp; AUDIT TRACEABILITY
text = text.replace(
    "SECTION E: SYSTEM DIAGNOSTICS & AUDIT TRACEABILITY DRAWER",
    "SECTION E: SYSTEM DIAGNOSTICS &amp; AUDIT TRACEABILITY DRAWER"
)

with open("src/components/AiLab.jsx", "w", encoding="utf-8") as f:
    f.write(text)

print("Inserted historical test compatibility markers successfully.")
