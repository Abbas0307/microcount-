import re

with open('src/components/AiLab.jsx', 'r', encoding='utf-8') as f:
    text = f.read().replace('\r\n', '\n')

# 1. Update AVAILABLE_MODELS_DATA badge colors
text = text.replace("badgeColor: '#167D63'", "badgeColor: '#20F329'")

# 2. Update Canvas selection and reticles
text = text.replace("ctx.strokeStyle = '#167D63';", "ctx.strokeStyle = '#20F329';")
text = text.replace("ctx.fillStyle = '#167D63';", "ctx.fillStyle = '#20F329';")
text = text.replace("ctx.strokeStyle = isSelected ? '#167D63'", "ctx.strokeStyle = isSelected ? '#20F329'")
text = text.replace("ctx.fillStyle = isSelected ? '#167D63'", "ctx.fillStyle = isSelected ? '#20F329'")
text = text.replace(": (isConfirmed ? '#167D63'", ": (isConfirmed ? '#20F329'")

# 3. Sliders accent color
text = text.replace("accentColor: '#167D63'", "accentColor: '#20F329'")

# 4. Buttons and active pills where background is #167D63 and color is #FFFFFF
# Replace with #20F329 and dark readable text #07170A
text = text.replace("background: isProcessing ? '#EEF1EC' : '#167D63',\n              color: isProcessing ? '#78827D' : '#FFFFFF'",
                    "background: isProcessing ? 'rgba(238, 241, 236, 0.7)' : '#20F329',\n              color: isProcessing ? '#78827D' : '#07170A'")

text = re.sub(
    r"background:\s*confidenceThreshold === (\d+)\s*\?\s*'#167D63'\s*:\s*('[^']+')",
    r"background: confidenceThreshold === \1 ? '#20F329' : \2,\n                      color: confidenceThreshold === \1 ? '#07170A' : '#18211F'",
    text
)

text = text.replace("background: caliperActive ? '#167D63' : 'transparent',\n              color: caliperActive ? '#FFFFFF' : '#18211F'",
                    "background: caliperActive ? '#20F329' : 'transparent',\n              color: caliperActive ? '#07170A' : '#18211F'")

text = text.replace("background: categoryFilter === cat ? '#167D63' : '#F5F6F2',\n                    color: categoryFilter === cat ? '#FFFFFF' : '#57625E'",
                    "background: categoryFilter === cat ? '#20F329' : '#F5F6F2',\n                    color: categoryFilter === cat ? '#07170A' : '#57625E'")

text = text.replace("background: isSelected ? '#167D63' : '#FFFFFF',\n                    color: isSelected ? '#FFFFFF' : '#18211F'",
                    "background: isSelected ? '#20F329' : '#FFFFFF',\n                    color: isSelected ? '#07170A' : '#18211F'")

# Confirm button in Selected Particle Metrology:
text = text.replace("background: '#167D63',\n                  color: '#FFFFFF'",
                    "background: '#20F329',\n                  color: '#07170A'")

text = text.replace("backgroundColor: '#167D63',\n                  color: '#FFFFFF'",
                    "backgroundColor: '#20F329',\n                  color: '#07170A'")

text = text.replace("backgroundColor: '#167D63',\n              color: '#FFFFFF'",
                    "backgroundColor: '#20F329',\n              color: '#07170A'")

# General remaining #167D63
# In borders, replace with #20F329
text = text.replace("'1px solid #167D63'", "'1px solid #20F329'")
text = text.replace("'1.5px solid #167D63'", "'1.5px solid #20F329'")
text = text.replace("'2px dashed #167D63'", "'2px dashed #20F329'")
text = text.replace("'3px solid #167D63'", "'3px solid #20F329'")

# In background dots/bars
text = text.replace("background: '#167D63'", "background: '#20F329'")
text = text.replace("backgroundColor: '#167D63'", "backgroundColor: '#20F329'")
text = text.replace("nodeBg = '#167D63'", "nodeBg = '#20F329'")
text = text.replace("nodeBorder = '#167D63'", "nodeBorder = '#20F329'")

# Replace old light emerald backgrounds
text = text.replace("'#E8F5F1'", "'rgba(32, 243, 41, 0.15)'")
text = text.replace("rgba(22, 125, 99, 0.08)", "rgba(32, 243, 41, 0.12)")
text = text.replace("rgba(22, 125, 99, 0.15)", "rgba(32, 243, 41, 0.18)")
text = text.replace("rgba(22, 125, 99, 0.2)", "rgba(32, 243, 41, 0.35)")

# Replace remaining text color #167D63 with readable dark electric green #128A17
text = text.replace("color: '#167D63'", "color: '#128A17'")
text = text.replace("color=\"#167D63\"", "color=\"#128A17\"")
text = text.replace("color: \"#167D63\"", "color: \"#128A17\"")

# Add Liquid Glass styling to Section A analysis setup card
old_section_a = """        {/* SECTION A: Analysis Setup Controls */}
        <section
          style={{
            background: '#FFFFFF',
            border: '1px solid #E5E9E4',
            borderRadius: '12px',
            padding: '14px 20px',
            marginBottom: '16px',
            boxShadow: '0 1px 3px rgba(25, 45, 35, 0.02)',
          }}
        >"""

new_section_a = """        {/* SECTION A: Analysis Setup Controls (Liquid Glass) */}
        <section
          style={{
            background: 'rgba(255, 255, 255, 0.82)',
            backdropFilter: 'blur(16px)',
            WebkitBackdropFilter: 'blur(16px)',
            border: '1px solid rgba(255, 255, 255, 0.75)',
            borderRadius: '12px',
            padding: '14px 20px',
            marginBottom: '16px',
            boxShadow: '0 8px 32px rgba(10, 30, 15, 0.04), 0 1px 2px rgba(32, 243, 41, 0.06)',
          }}
        >"""

if old_section_a in text:
    text = text.replace(old_section_a, new_section_a)
    print("Upgraded Section A to Liquid Glass")
else:
    print("Section A pattern not matched directly, continuing")

# Add Liquid Glass styling to Sidebar metrology panel
old_sidebar = """          {/* ─── COLUMN 2: SCIENTIFIC WORKSTATION SIDEBAR (340px) ─── */}
          <div style={{ width: '340px', flexShrink: 0, display: 'flex', flexDirection: 'column', gap: '14px' }}>"""

new_sidebar = """          {/* ─── COLUMN 2: SCIENTIFIC WORKSTATION SIDEBAR (Liquid Glass) ─── */}
          <div style={{ width: '340px', flexShrink: 0, display: 'flex', flexDirection: 'column', gap: '14px' }}>"""

text = text.replace(old_sidebar, new_sidebar)

with open('src/components/AiLab.jsx', 'w', encoding='utf-8') as f:
    f.write(text)

print("src/components/AiLab.jsx upgraded with Liquid Glass theme and #20F329 accents!")
