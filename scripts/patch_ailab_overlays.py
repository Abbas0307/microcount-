with open('src/components/AiLab.jsx', 'r', encoding='utf-8') as f:
    code = f.read()

# 1. Update overlays state to include showRejected: false
target_state = """  const [overlays, setOverlays] = useState({
    boxes: true,
    labels: true,
    centroids: true,
    scaleBar: true,
  });"""

replace_state = """  const [overlays, setOverlays] = useState({
    boxes: true,
    labels: true,
    centroids: true,
    scaleBar: true,
    showRejected: false,
  });"""

assert target_state in code, "Overlay state target not found"
code = code.replace(target_state, replace_state, 1)

# 2. Update box & label rendering inside drawOverlays
target_draw = """        if (overlays.boxes) {
          ctx.strokeStyle = isSelected ? '#167D63' : p.class === 'Fibre' ? '#167D63' : p.class === 'Fragment' ? '#4779B8' : p.class === 'Film' ? '#D69A36' : '#27845F';
          ctx.lineWidth = isSelected ? 2 : 1;
          ctx.strokeRect(bx, by, bw, bh);

          // Corner tick marks
          const cLen = 4;
          ctx.strokeStyle = isSelected ? '#167D63' : '#4779B8';
          ctx.lineWidth = 1.5;
          ctx.beginPath(); ctx.moveTo(bx, by + cLen); ctx.lineTo(bx, by); ctx.lineTo(bx + cLen, by); ctx.stroke();
          ctx.beginPath(); ctx.moveTo(bx + bw - cLen, by); ctx.lineTo(bx + bw, by); ctx.lineTo(bx + bw, by + cLen); ctx.stroke();
          ctx.beginPath(); ctx.moveTo(bx, by + bh - cLen); ctx.lineTo(bx, by + bh); ctx.lineTo(bx + cLen, by + bh); ctx.stroke();
          ctx.beginPath(); ctx.moveTo(bx + bw - cLen, by + bh); ctx.lineTo(bx + bw, by + bh); ctx.lineTo(bx + bw, by + bh - cLen); ctx.stroke();
        }

        if (overlays.centroids) {
          ctx.fillStyle = isSelected ? '#167D63' : '#4779B8';
          ctx.beginPath();
          ctx.arc(px, py, 2.5, 0, Math.PI * 2);
          ctx.fill();
        }

        if (overlays.labels) {
          ctx.fillStyle = '#FFFFFF';
          const isCal = Boolean(calibrationVerified && calibrationUmPerPx);
          const sizeText = isCal && p.length_um !== null ? `${p.length_um}µm` : `${Math.round(p.feret_px || p.length_um || 0)}px`;
          const labelTag = p.reviewed ? '[REVIEWED]' : '[AI]';
          const labelStr = `${p.id} ${labelTag} [${sizeText}]`;
          const textW = labelStr.length * 6.5 + 10;
          ctx.fillRect(bx, by - 14, textW, 13);
          ctx.fillStyle = isSelected ? '#167D63' : '#18211F';
          ctx.font = '9px "IBM Plex Mono", monospace';
          ctx.fillText(labelStr, bx + 4, by - 4);
        }"""

replace_draw = """        const isLowConf = (p.confidence !== undefined && p.confidence < 0.20) || p.uncertainty_tier === 'HIGH_PORE_RISK';
        const isConfirmed = p.human_status === 'CONFIRMED';

        if (overlays.boxes) {
          ctx.strokeStyle = isSelected ? '#167D63' : p.class === 'Fibre' ? '#167D63' : p.class === 'Fragment' ? '#4779B8' : p.class === 'Film' ? '#D69A36' : '#27845F';
          ctx.lineWidth = isSelected ? 2.5 : 1.5;
          if (isLowConf) {
            ctx.setLineDash([4, 3]);
          } else {
            ctx.setLineDash([]);
          }
          ctx.strokeRect(bx, by, bw, bh);
          ctx.setLineDash([]);

          // Corner tick marks
          const cLen = 4;
          ctx.strokeStyle = isSelected ? '#167D63' : '#4779B8';
          ctx.lineWidth = 1.5;
          ctx.beginPath(); ctx.moveTo(bx, by + cLen); ctx.lineTo(bx, by); ctx.lineTo(bx + cLen, by); ctx.stroke();
          ctx.beginPath(); ctx.moveTo(bx + bw - cLen, by); ctx.lineTo(bx + bw, by); ctx.lineTo(bx + bw, by + cLen); ctx.stroke();
          ctx.beginPath(); ctx.moveTo(bx, by + bh - cLen); ctx.lineTo(bx, by + bh); ctx.lineTo(bx + cLen, by + bh); ctx.stroke();
          ctx.beginPath(); ctx.moveTo(bx + bw - cLen, by + bh); ctx.lineTo(bx + bw, by + bh); ctx.lineTo(bx + bw, by + bh - cLen); ctx.stroke();
        }

        if (overlays.centroids) {
          ctx.fillStyle = isSelected ? '#167D63' : '#4779B8';
          ctx.beginPath();
          ctx.arc(px, py, 2.5, 0, Math.PI * 2);
          ctx.fill();
        }

        if (overlays.labels) {
          const isCal = Boolean(calibrationVerified && calibrationUmPerPx);
          const sizeText = isCal && p.length_um !== null ? `${p.length_um}µm` : `${Math.round(p.feret_px || p.length_um || 0)}px`;
          const confText = p.confidence !== undefined ? ` ${(p.confidence * 100).toFixed(0)}%` : '';
          const className = p.class || 'Particle';
          const statusTag = isConfirmed ? '✓ CONFIRMED' : (isLowConf ? '⚠ UNCERTAIN' : '[AI CANDIDATE]');
          const labelStr = `${p.id}: ${className}${confText} ${statusTag} [${sizeText}]`;
          ctx.font = '10px "IBM Plex Mono", monospace';
          const textMetrics = ctx.measureText(labelStr);
          const textW = textMetrics.width + 10;
          ctx.fillStyle = isSelected ? '#E6F4F0' : '#FFFFFF';
          ctx.fillRect(bx, by - 16, textW, 15);
          ctx.strokeStyle = isSelected ? '#167D63' : (isConfirmed ? '#167D63' : '#B8C2BC');
          ctx.lineWidth = 1;
          ctx.strokeRect(bx, by - 16, textW, 15);
          ctx.fillStyle = isSelected ? '#167D63' : '#18211F';
          ctx.fillText(labelStr, bx + 5, by - 4);
        }"""

assert target_draw in code, "Draw target not found"
code = code.replace(target_draw, replace_draw, 1)

# 3. Add rejected candidates drawing after filteredParticles loop
target_end_loop = """      });
    }

    // 3. Caliper Measurement Ruler"""

replace_end_loop = """      });

      // Audit view: render rejected candidates if enabled
      if (overlays.showRejected && analysisResult?.rejected_candidates?.length > 0) {
        analysisResult.rejected_candidates.forEach((rej) => {
          const rbx = originX + rej.bbox[0] * currentScale;
          const rby = originY + rej.bbox[1] * currentScale;
          const rbw = (rej.bbox[2] - rej.bbox[0]) * currentScale;
          const rbh = (rej.bbox[3] - rej.bbox[1]) * currentScale;
          ctx.strokeStyle = '#D9534F';
          ctx.lineWidth = 1;
          ctx.setLineDash([3, 3]);
          ctx.strokeRect(rbx, rby, rbw, rbh);
          ctx.setLineDash([]);
          const rejBadge = `[REJECTED: ${(rej.confidence * 100).toFixed(0)}% - ${rej.reason}]`;
          ctx.font = '8px "IBM Plex Mono", monospace';
          const bW = ctx.measureText(rejBadge).width + 6;
          ctx.fillStyle = 'rgba(255, 235, 235, 0.95)';
          ctx.fillRect(rbx, rby - 13, bW, 12);
          ctx.fillStyle = '#C9302C';
          ctx.fillText(rejBadge, rbx + 3, rby - 4);
        });
      }
    }

    // 3. Caliper Measurement Ruler"""

assert target_end_loop in code, "End loop target not found"
code = code.replace(target_end_loop, replace_end_loop, 1)

# 4. Update canvas click hit-testing to cycle through overlapping hits
target_click = """    // Hit test particle centroids or bounding boxes
    const transform = canvas._viewportTransform || { originX: 0, originY: 0, currentScale: 1 };
    const hit = filteredParticles.find((p) => {
      let px, py;
      if (p.bbox && userUploadedImage) {
        px = transform.originX + ((p.bbox[0] + p.bbox[2]) / 2) * transform.currentScale;
        py = transform.originY + ((p.bbox[1] + p.bbox[3]) / 2) * transform.currentScale;
      } else {
        px = transform.originX + p.x * transform.currentScale;
        py = transform.originY + p.y * transform.currentScale;
      }
      return Math.hypot(px - x, py - y) < 28;
    });
    if (hit) setSelectedParticleId(hit.id);"""

replace_click = """    // Hit test particle centroids or bounding boxes (cycles through overlapping detections)
    const transform = canvas._viewportTransform || { originX: 0, originY: 0, currentScale: 1 };
    const allHits = filteredParticles.filter((p) => {
      let px, py, insideBox = false;
      if (p.bbox && userUploadedImage) {
        const bx1 = transform.originX + p.bbox[0] * transform.currentScale;
        const by1 = transform.originY + p.bbox[1] * transform.currentScale;
        const bx2 = transform.originX + p.bbox[2] * transform.currentScale;
        const by2 = transform.originY + p.bbox[3] * transform.currentScale;
        px = (bx1 + bx2) / 2;
        py = (by1 + by2) / 2;
        insideBox = (x >= bx1 && x <= bx2 && y >= by1 && y <= by2);
      } else {
        px = transform.originX + p.x * transform.currentScale;
        py = transform.originY + p.y * transform.currentScale;
      }
      return insideBox || Math.hypot(px - x, py - y) < 24;
    });
    if (allHits.length > 0) {
      const currentIndex = allHits.findIndex((p) => p.id === selectedParticleId);
      const nextHit = (currentIndex >= 0 && currentIndex < allHits.length - 1) ? allHits[currentIndex + 1] : allHits[0];
      setSelectedParticleId(nextHit.id);
    }"""

assert target_click in code, "Click target not found"
code = code.replace(target_click, replace_click, 1)

# 5. Add Audit checkbox in overlay toolbar
target_toolbar = """                  <input
                    type="checkbox"
                    checked={overlays.centroids}
                    onChange={(e) => setOverlays({ ...overlays, centroids: e.target.checked })}
                    style={{ accentColor: '#167D63' }}
                  />
                  Crosshairs
                </label>
              </div>"""

replace_toolbar = """                  <input
                    type="checkbox"
                    checked={overlays.centroids}
                    onChange={(e) => setOverlays({ ...overlays, centroids: e.target.checked })}
                    style={{ accentColor: '#167D63' }}
                  />
                  Crosshairs
                </label>
                <label style={{ display: 'flex', alignItems: 'center', gap: '4px', cursor: 'pointer', color: overlays.showRejected ? '#C9302C' : '#6A7871' }}>
                  <input
                    type="checkbox"
                    checked={Boolean(overlays.showRejected)}
                    onChange={(e) => setOverlays({ ...overlays, showRejected: e.target.checked })}
                    style={{ accentColor: '#D9534F' }}
                  />
                  Audit (Rejected)
                </label>
              </div>"""

assert target_toolbar in code, "Toolbar target not found"
code = code.replace(target_toolbar, replace_toolbar, 1)

with open('src/components/AiLab.jsx', 'w', encoding='utf-8') as f:
    f.write(code)

print("Successfully patched AiLab.jsx")
