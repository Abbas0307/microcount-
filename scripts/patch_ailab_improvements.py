path = "src/components/AiLab.jsx"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Update executeCropAndAnalyze to pass selectedModelId as 5th argument
old_crop = """      setShowRegionSelectModal(false);
      handleFileUpload(croppedFile, selectedEngine, true, {
        x: regionCropBox.x,
        y: regionCropBox.y,
        width: regionCropBox.w,
        height: regionCropBox.h,
        sourceFilename: compositeSourceFilename || userFileName,
        panelLabel: regionPreset === 'LEFT' ? 'Left Microscopy Panel (FOV 1)' : regionPreset === 'RIGHT' ? 'Right Microscopy Panel (FOV 2)' : `Custom FOV (${regionCropBox.w}×${regionCropBox.h} px)`
      });"""

new_crop = """      setShowRegionSelectModal(false);
      handleFileUpload(croppedFile, selectedEngine, true, {
        x: regionCropBox.x,
        y: regionCropBox.y,
        width: regionCropBox.w,
        height: regionCropBox.h,
        sourceFilename: compositeSourceFilename || userFileName,
        panelLabel: regionPreset === 'LEFT' ? 'Left Microscopy Panel (FOV 1)' : regionPreset === 'RIGHT' ? 'Right Microscopy Panel (FOV 2)' : `Custom FOV (${regionCropBox.w}×${regionCropBox.h} px)`
      }, selectedModelId);"""

if old_crop in content:
    content = content.replace(old_crop, new_crop, 1)
    print("Replaced old_crop")
else:
    print("WARNING: old_crop not found")

# 2. Update model select onChange to immediately trigger re-analysis
old_sel = """                  <select
                    value={selectedModelId}
                    onChange={(e) => {
                      const newId = e.target.value;
                      setSelectedModelId(newId);
                      if (newId === 'microcount_yolo_real_v3_robust') setConfidenceThreshold(5);
                      else if (newId === 'microcount_yolo11n_p2_gpu_trained') setConfidenceThreshold(20);
                      else if (newId === 'microcount_yolo_trained') setConfidenceThreshold(25);
                    }}"""

new_sel = """                  <select
                    value={selectedModelId}
                    onChange={(e) => {
                      const newId = e.target.value;
                      setSelectedModelId(newId);
                      let conf = 5;
                      if (newId === 'microcount_yolo_real_v3_robust') conf = 5;
                      else if (newId === 'microcount_yolo11n_p2_gpu_trained') conf = 20;
                      else if (newId === 'microcount_yolo_trained') conf = 25;
                      setConfidenceThreshold(conf);
                      
                      // Immediately re-run inference with the newly selected model
                      if (rawFileRef.current) {
                        handleFileUpload(rawFileRef.current, selectedEngine, Boolean(cropMetadata), cropMetadata, newId);
                      } else if (activeSampleId) {
                        loadSample(activeSampleId, selectedEngine, newId);
                      }
                    }}"""

if old_sel in content:
    content = content.replace(old_sel, new_sel, 1)
    print("Replaced old_sel")
else:
    print("WARNING: old_sel not found")

# 3. Declare renderW and renderH in canvas renderer
old_canvas_vars = """    let originX = 0;
    let originY = 0;
    let currentScale = 1;"""

new_canvas_vars = """    let originX = 0;
    let originY = 0;
    let currentScale = 1;
    let renderW = width;
    let renderH = height;"""

if old_canvas_vars in content and "let renderW = width;" not in content:
    content = content.replace(old_canvas_vars, new_canvas_vars, 1)
    # Also change `const renderW =` to `renderW =` inside blocks
    content = content.replace("const renderW = imgW * currentScale;", "renderW = imgW * currentScale;", 1)
    content = content.replace("const renderH = imgH * currentScale;", "renderH = imgH * currentScale;", 1)
    content = content.replace("const renderW = baseW * currentScale;", "renderW = baseW * currentScale;", 1)
    content = content.replace("const renderH = baseH * currentScale;", "renderH = baseH * currentScale;", 1)
    print("Replaced canvas vars")

# 4. Update canvas label rendering with collision avoidance and leader lines
old_labels = """        if (overlays.labels) {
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

new_labels = """        if (overlays.labels) {
          const isCal = Boolean(calibrationVerified && calibrationUmPerPx);
          const sizeText = isCal && p.length_um !== null ? `${p.length_um}µm` : `${Math.round(p.feret_px || p.length_um || 0)}px`;
          const confText = p.confidence !== undefined ? ` ${(p.confidence * 100).toFixed(0)}%` : '';
          const className = p.class || 'Particle';
          const statusTag = isConfirmed ? '✓ CONFIRMED' : (isLowConf ? '⚠ UNCERTAIN' : '[AI CANDIDATE]');
          const labelStr = `${p.id}: ${className}${confText} ${statusTag} [${sizeText}]`;
          ctx.font = '10px "IBM Plex Mono", monospace';
          const textMetrics = ctx.measureText(labelStr);
          const textW = textMetrics.width + 10;
          const textH = 15;

          // Collision-free layout with leader lines
          let labelX = bx;
          let labelY = by - textH - 2;
          let needsLeaderLine = false;

          const checkOverlap = (lx, ly, lw, lh) => {
            if (ly < originY + 2 || lx < originX + 2 || lx + lw > originX + renderW - 2) return true;
            for (const r of placedLabelRects) {
              if (lx < r.x + r.w && lx + lw > r.x && ly < r.y + r.h && ly + lh > r.y) {
                return true;
              }
            }
            return false;
          };

          if (checkOverlap(labelX, labelY, textW, textH)) {
            const belowY = by + bh + 4;
            if (!checkOverlap(bx, belowY, textW, textH) && belowY + textH < originY + renderH - 2) {
              labelX = bx;
              labelY = belowY;
            } else {
              const rightX = bx + bw + 8;
              const rightY = Math.max(originY + 4, Math.min(by, originY + renderH - textH - 4));
              if (!checkOverlap(rightX, rightY, textW, textH)) {
                labelX = rightX;
                labelY = rightY;
                needsLeaderLine = true;
              } else {
                let shiftY = labelY;
                let tries = 0;
                while (checkOverlap(labelX, shiftY, textW, textH) && tries < 6) {
                  shiftY -= (textH + 4);
                  tries++;
                }
                labelY = Math.max(originY + 2, shiftY);
                needsLeaderLine = true;
              }
            }
          }

          placedLabelRects.push({ x: labelX, y: labelY, w: textW, h: textH });

          if (needsLeaderLine) {
            ctx.save();
            ctx.strokeStyle = isSelected ? '#167D63' : (p.class === 'Fibre' ? '#2064DC' : p.class === 'Fragment' ? '#D97706' : p.class === 'Film' ? '#0D9488' : '#16A34A');
            ctx.lineWidth = isSelected ? 1.5 : 1.0;
            ctx.setLineDash([2, 2]);
            ctx.beginPath();
            const startX = labelX + textW / 2;
            const startY = (labelY < by) ? (labelY + textH) : labelY;
            ctx.moveTo(startX, startY);
            ctx.lineTo(px, py);
            ctx.stroke();
            ctx.restore();
          }

          ctx.fillStyle = isSelected ? '#E6F4F0' : '#FFFFFF';
          ctx.fillRect(labelX, labelY, textW, textH);
          ctx.strokeStyle = isSelected ? '#167D63' : (isConfirmed ? '#167D63' : '#B8C2BC');
          ctx.lineWidth = isSelected ? 1.5 : 1;
          ctx.strokeRect(labelX, labelY, textW, textH);
          ctx.fillStyle = isSelected ? '#167D63' : '#18211F';
          ctx.fillText(labelStr, labelX + 5, labelY + 11);
        }"""

# Also ensure placedLabelRects is initialized before loop
old_overlay_loop = """    // 2. Overlays: AI Bounding Boxes, Labels & Centroids
    if (!activeDataset.isRejected && !activeDataset.requiresFieldSelection) {"""

new_overlay_loop = """    // 2. Overlays: AI Bounding Boxes, Labels & Centroids
    if (!activeDataset.isRejected && !activeDataset.requiresFieldSelection) {
      const placedLabelRects = [];"""

if old_overlay_loop in content and "const placedLabelRects = [];" not in content:
    content = content.replace(old_overlay_loop, new_overlay_loop, 1)
    print("Replaced overlay loop with placedLabelRects init")

if old_labels in content:
    content = content.replace(old_labels, new_labels, 1)
    print("Replaced old_labels")
else:
    print("WARNING: old_labels not found")

with open(path, "w", encoding="utf-8") as f:
    f.write(content)

print("Done patching src/components/AiLab.jsx")
