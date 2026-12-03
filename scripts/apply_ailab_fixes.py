with open('src/components/AiLab.jsx', 'r', encoding='utf-8', newline='') as f:
    content = f.read()

# Normalize matching by converting target to file's newline style
nl = '\r\n' if '\r\n' in content else '\n'

def norm(text):
    return text.replace('\r\n', '\n').replace('\n', nl)

old_cell = norm("""            circularity: p.pixels?.circularity || 0,
            conf: Math.round((p.confidence || 0.9) * 100),""")
new_cell = norm("""            circularity: p.pixels?.circularity || 0,
            confidence: p.confidence,
            conf: Math.round((p.confidence || 0.9) * 100),""")

assert old_cell in content, "old_cell not found"
content = content.replace(old_cell, new_cell, 1)

old_upload = norm("""  const handleFileUpload = async (file, overrideEngine = null, isCrop = false, cropInfo = null, overrideModel = null) => {
    if (!file || !file.type.startsWith('image/')) return;
    rawFileRef.current = file;
    setUserFileName(file.name);
    setIsProcessing(true);
    setRejectionNotice(null);""")

new_upload = norm("""  const handleFileUpload = async (fileOrEvent, overrideEngine = null, isCrop = false, cropInfo = null, overrideModel = null) => {
    // Resolve file from either direct File object or change Event
    let file = fileOrEvent;
    if (fileOrEvent && fileOrEvent.target && fileOrEvent.target.files) {
      file = fileOrEvent.target.files[0];
    }
    if (!file) return;

    // Validate image format
    const isImage = file.type?.startsWith('image/') || /\\.(png|jpe?g|tif|tiff|bmp|webp)$/i.test(file.name || '');
    if (!isImage) {
      setFeedbackToast('Disqualified: Uploaded file must be an image format (.png, .jpg, .jpeg, .tif).');
      if (fileInputRef.current) fileInputRef.current.value = '';
      return;
    }

    // Reset file input value so duplicate uploads re-trigger
    if (fileInputRef.current) fileInputRef.current.value = '';

    // Clear previous analysis results immediately to prevent stale overlays
    setAnalysisResult(null);
    setSelectedParticleId(null);
    rawFileRef.current = file;
    setUserFileName(file.name);
    setIsProcessing(true);
    setRejectionNotice(null);""")

assert old_upload in content, "old_upload not found"
content = content.replace(old_upload, new_upload, 1)

old_viewport = norm("""            <div
              style={{
                flex: 1,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                background: '#FAFBF9',
                overflow: 'hidden',
                position: 'relative',
              }}
            >
              <canvas
                ref={canvasRef}""")

new_viewport = norm("""            <div
              onDragOver={(e) => { e.preventDefault(); e.stopPropagation(); }}
              onDrop={(e) => {
                e.preventDefault();
                e.stopPropagation();
                if (e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files.length > 0) {
                  handleFileUpload(e.dataTransfer.files[0]);
                }
              }}
              style={{
                flex: 1,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                background: '#FAFBF9',
                overflow: 'hidden',
                position: 'relative',
              }}
            >
              <canvas
                ref={canvasRef}""")

assert old_viewport in content, "old_viewport not found"
content = content.replace(old_viewport, new_viewport, 1)

with open('src/components/AiLab.jsx', 'w', encoding='utf-8', newline='') as f:
    f.write(content)

print("Successfully applied fixes to src/components/AiLab.jsx")
