path = "src/components/AiLab.jsx"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

target = """                        <div>
                          <span style={{ color: '#78827D' }}>Feret Length: </span>
                          <strong>{selectedParticle.length_um ? `${selectedParticle.length_um.toFixed(1)} µm` : `${Math.round(selectedParticle.feret_px || 0)} px`}</strong>
                        </div>
                        <div>
                          <span style={{ color: '#78827D' }}>Feret Width: </span>
                          <strong>{selectedParticle.width_um ? `${selectedParticle.width_um.toFixed(1)} µm` : `${Math.round(selectedParticle.width_px || 0)} px`}</strong>
                        </div>
                        <div>
                          <span style={{ color: '#78827D' }}>Area: </span>
                          <strong>{selectedParticle.area_um2 ? `${selectedParticle.area_um2.toFixed(1)} µm²` : `${Math.round(selectedParticle.area_px || 0)} px²`}</strong>
                        </div>
                        <div>
                          <span style={{ color: '#78827D' }}>Aspect Ratio: </span>
                          <strong>{(selectedParticle.aspect_ratio || (selectedParticle.feret_px / Math.max(1, selectedParticle.width_px))).toFixed(2)}</strong>
                        </div>"""

replacement = """                        <div>
                          <span style={{ color: '#78827D' }}>Feret Length: </span>
                          <strong>{selectedParticle.length_um ? `${selectedParticle.length_um.toFixed(1)} µm` : `${Math.round(selectedParticle.feret_px || 0)} px${selectedParticle.class === 'Fibre' ? ' (Centerline)' : ''}`}</strong>
                        </div>
                        <div>
                          <span style={{ color: '#78827D' }}>Feret Width: </span>
                          <strong>{selectedParticle.width_um ? `${selectedParticle.width_um.toFixed(1)} µm` : `${(selectedParticle.width_px || 0).toFixed(1)} px${selectedParticle.class === 'Fibre' ? ' (Thickness)' : ''}`}</strong>
                        </div>
                        <div>
                          <span style={{ color: '#78827D' }}>Area: </span>
                          <strong>{selectedParticle.area_um2 ? `${selectedParticle.area_um2.toFixed(1)} µm²` : `${Math.round(selectedParticle.area_px || 0)} px²`}</strong>
                        </div>
                        <div>
                          <span style={{ color: '#78827D' }}>Aspect Ratio: </span>
                          <strong>{(selectedParticle.aspect_ratio || (selectedParticle.feret_px / Math.max(0.1, selectedParticle.width_px))).toFixed(2)}</strong>
                        </div>"""

if target in content:
    content = content.replace(target, replacement, 1)
    print("Replaced target in AiLab.jsx")
else:
    # Try CRLF
    target_crlf = target.replace("\n", "\r\n")
    replacement_crlf = replacement.replace("\n", "\r\n")
    if target_crlf in content:
        content = content.replace(target_crlf, replacement_crlf, 1)
        print("Replaced CRLF target in AiLab.jsx")
    else:
        print("WARNING: target not found in AiLab.jsx")

with open(path, "w", encoding="utf-8") as f:
    f.write(content)

print("Done patching AiLab.jsx")
