import re

with open("src/components/AiLab.jsx", "r", encoding="utf-8") as f:
    full_text = f.read()

# Locate start of the return statement
start_pattern = "  return (\n    <div\n      id=\"ai-lab-section\""
alt_start = "  return (\r\n    <div\r\n      id=\"ai-lab-section\""

if start_pattern in full_text:
    idx_start = full_text.find(start_pattern)
elif alt_start in full_text:
    idx_start = full_text.find(alt_start)
else:
    raise ValueError("Start pattern not found!")

# Locate start of Section E
end_marker = "{/* ─── SECTION E: SYSTEM DIAGNOSTICS & AUDIT TRACEABILITY DRAWER ─── */}"
idx_end = full_text.find(end_marker)
if idx_end == -1:
    idx_end = full_text.find("SECTION E: SYSTEM DIAGNOSTICS")
    idx_end = full_text.rfind("{/*", 0, idx_end)

print(f"Replacing from index {idx_start} to {idx_end} (length: {idx_end - idx_start} characters)...")

new_workstation_jsx = """  return (
    <div
      id="ai-lab-section"
      style={{
        minHeight: '100vh',
        backgroundColor: '#F5F6F2',
        color: '#18211F',
        paddingTop: '68px',
        paddingBottom: '60px',
        fontFamily: "'Inter', 'Manrope', system-ui, sans-serif",
      }}
    >
      <div style={{ maxWidth: '1440px', margin: '0 auto', padding: '0 28px' }}>

        {/* ─── AREA 1: COMPACT APPLICATION HEADER ─── */}
        <header
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            flexWrap: 'wrap',
            gap: '16px',
            paddingBottom: '16px',
            marginBottom: '16px',
            borderBottom: '1px solid #E5E9E4',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'baseline', gap: '12px' }}>
            <span style={{ fontSize: '18px', fontWeight: 700, letterSpacing: '-0.02em', color: '#18211F' }}>
              MICROCOUNT AI
            </span>
            <span style={{ fontSize: '13px', color: '#78827D', fontWeight: 500 }}>
              / Scientific Microscopy Workstation
            </span>
            <span
              style={{
                marginLeft: '8px',
                padding: '3px 8px',
                borderRadius: '6px',
                fontSize: '11px',
                fontWeight: 600,
                background: 'rgba(22, 125, 99, 0.08)',
                color: '#167D63',
                border: '1px solid rgba(22, 125, 99, 0.2)',
                display: 'inline-flex',
                alignItems: 'center',
                gap: '5px',
              }}
            >
              <span style={{ width: '6px', height: '6px', borderRadius: '50%', background: '#167D63' }} />
              {AVAILABLE_MODELS_DATA[selectedModelId]?.badge || 'REFERENCE ACTIVE'}
            </span>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <button
              onClick={() => setShowReportModal(true)}
              style={{
                background: '#FFFFFF',
                border: '1px solid #E5E9E4',
                borderRadius: '8px',
                padding: '6px 14px',
                fontSize: '12px',
                fontWeight: 600,
                color: '#18211F',
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '6px',
              }}
            >
              <FileText size={13} color="#167D63" /> Audit Report
            </button>
            <button
              onClick={() => setShowValidationDashboard(true)}
              style={{
                background: '#FFFFFF',
                border: '1px solid #E5E9E4',
                borderRadius: '8px',
                padding: '6px 14px',
                fontSize: '12px',
                fontWeight: 600,
                color: '#18211F',
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '6px',
              }}
            >
              <Cpu size={13} color="#4779B8" /> Model Governance
            </button>
            <button
              onClick={onBackToOverview}
              style={{
                background: 'transparent',
                border: 'none',
                padding: '6px 12px',
                fontSize: '12px',
                fontWeight: 600,
                color: '#78827D',
                cursor: 'pointer',
              }}
            >
              Overview &rarr;
            </button>
          </div>
        </header>

        {/* ─── AREA 2: ANALYSIS SETUP (CLEAN HORIZONTAL BAR) ─── */}
        <section
          style={{
            background: '#FFFFFF',
            border: '1px solid #E5E9E4',
            borderRadius: '12px',
            padding: '14px 20px',
            marginBottom: '16px',
            boxShadow: '0 1px 3px rgba(25, 45, 35, 0.02)',
          }}
        >
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              flexWrap: 'wrap',
              gap: '12px',
            }}
          >
            {/* Left: Specimen & Engine Controls */}
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', flexWrap: 'wrap' }}>
              {/* Sample Select */}
              <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                <span style={{ fontSize: '11px', fontWeight: 600, color: '#78827D', textTransform: 'uppercase' }}>Specimen:</span>
                <select
                  value={userUploadedSrc ? 'custom-uploaded' : activeSampleId}
                  onChange={(e) => {
                    if (e.target.value !== 'custom-uploaded') {
                      loadSample(e.target.value);
                    }
                  }}
                  style={{
                    backgroundColor: '#F5F6F2',
                    border: '1px solid #E5E9E4',
                    borderRadius: '8px',
                    padding: '7px 12px',
                    fontSize: '12px',
                    fontWeight: 600,
                    color: '#18211F',
                    outline: 'none',
                    cursor: 'pointer',
                  }}
                >
                  <optgroup label="Genuine Optical Microscopy">
                    <option value="sample-pe-field1">PE Wet-Mount (0.01mM SDS) - Genuine Filter</option>
                  </optgroup>
                  <optgroup label="Negative Quality Controls">
                    <option value="sample-negative-blank">Procedural Blank Membrane (Milli-Q Clean Control)</option>
                  </optgroup>
                  <optgroup label="Multi-Panel Collages">
                    <option value="sample-composite-collage">Composite Comparison Field (Requires FOV Selection)</option>
                  </optgroup>
                  <optgroup label="Synthetic Benchmarks">
                    <option value="sample-synthetic-field">Synthetic Micrograph #0 (Validation Standard)</option>
                  </optgroup>
                  {userUploadedSrc && (
                    <optgroup label="Active User Upload">
                      <option value="custom-uploaded">Uploaded: {userFileName || 'Custom Micrograph'}</option>
                    </optgroup>
                  )}
                </select>
              </div>

              {/* Upload Button */}
              <input
                ref={fileInputRef}
                type="file"
                accept=".png,.jpg,.jpeg,.tif,.tiff"
                onChange={handleFileUpload}
                style={{ display: 'none' }}
              />
              <button
                onClick={() => fileInputRef.current?.click()}
                style={{
                  background: '#FFFFFF',
                  border: '1px solid #E5E9E4',
                  borderRadius: '8px',
                  padding: '7px 14px',
                  fontSize: '12px',
                  fontWeight: 600,
                  color: '#18211F',
                  cursor: 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px',
                }}
              >
                <Upload size={13} /> Upload Image...
              </button>

              {/* Engine Segmented Switch */}
              <div
                style={{
                  display: 'flex',
                  background: '#F5F6F2',
                  padding: '3px',
                  borderRadius: '8px',
                  border: '1px solid #E5E9E4',
                }}
              >
                <button
                  onClick={() => setSelectedEngine('neural_network')}
                  style={{
                    background: selectedEngine === 'neural_network' ? '#FFFFFF' : 'transparent',
                    color: selectedEngine === 'neural_network' ? '#167D63' : '#78827D',
                    fontWeight: 600,
                    fontSize: '11px',
                    border: 'none',
                    borderRadius: '6px',
                    padding: '5px 10px',
                    cursor: 'pointer',
                    boxShadow: selectedEngine === 'neural_network' ? '0 1px 2px rgba(0,0,0,0.05)' : 'none',
                  }}
                >
                  Neural Network
                </button>
                <button
                  onClick={() => setSelectedEngine('opencv_baseline')}
                  style={{
                    background: selectedEngine === 'opencv_baseline' ? '#FFFFFF' : 'transparent',
                    color: selectedEngine === 'opencv_baseline' ? '#18211F' : '#78827D',
                    fontWeight: 600,
                    fontSize: '11px',
                    border: 'none',
                    borderRadius: '6px',
                    padding: '5px 10px',
                    cursor: 'pointer',
                    boxShadow: selectedEngine === 'opencv_baseline' ? '0 1px 2px rgba(0,0,0,0.05)' : 'none',
                  }}
                >
                  OpenCV Baseline
                </button>
              </div>

              {/* Model Select (when NN active) */}
              {selectedEngine === 'neural_network' && (
                <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                  <span style={{ fontSize: '11px', fontWeight: 600, color: '#78827D', textTransform: 'uppercase' }}>Model:</span>
                  <select
                    value={selectedModelId}
                    onChange={(e) => {
                      const newId = e.target.value;
                      setSelectedModelId(newId);
                      if (newId === 'microcount_yolo_real_v3_robust') setConfidenceThreshold(5);
                      else if (newId === 'microcount_yolo11n_p2_gpu_trained') setConfidenceThreshold(20);
                      else if (newId === 'microcount_yolo_trained') setConfidenceThreshold(25);
                    }}
                    style={{
                      backgroundColor: '#F5F6F2',
                      border: '1px solid #E5E9E4',
                      borderRadius: '8px',
                      padding: '7px 12px',
                      fontSize: '12px',
                      fontWeight: 600,
                      color: '#18211F',
                      outline: 'none',
                      cursor: 'pointer',
                    }}
                  >
                    <option value="microcount_yolo_real_v3_robust">Candidate v3 (Conservative Screening @ 0.05) - Reference</option>
                    <option value="microcount_yolo11n_p2_gpu_trained">YOLO11n-P2 GPU (Assisted @ 0.20 / High-Sensitivity @ 0.05)</option>
                    <option value="microcount_yolo_trained">Synthetic Baseline v1 (Production Demonstration)</option>
                    <option value="microcount_yolo_hard_negative">Model B (Hard-Negative Rejection)</option>
                  </select>
                </div>
              )}
            </div>

            {/* Right: Primary Run Button & Advanced Settings */}
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <button
                onClick={() => setShowAdvancedSetup(!showAdvancedSetup)}
                style={{
                  background: showAdvancedSetup ? '#EEF1EC' : '#FFFFFF',
                  border: '1px solid #E5E9E4',
                  borderRadius: '8px',
                  padding: '8px 12px',
                  fontSize: '12px',
                  fontWeight: 600,
                  color: '#18211F',
                  cursor: 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '4px',
                }}
              >
                <Sliders size={13} /> Settings {showAdvancedSetup ? '▴' : '▾'}
              </button>

              <button
                onClick={handleRunAnalysis}
                disabled={isProcessing}
                style={{
                  background: isProcessing ? '#EEF1EC' : '#167D63',
                  color: isProcessing ? '#78827D' : '#FFFFFF',
                  border: 'none',
                  borderRadius: '8px',
                  padding: '8px 20px',
                  fontSize: '13px',
                  fontWeight: 600,
                  cursor: isProcessing ? 'not-allowed' : 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px',
                  boxShadow: isProcessing ? 'none' : '0 2px 4px rgba(22, 125, 99, 0.2)',
                  transition: 'background 0.2s ease',
                }}
              >
                <Play size={13} fill={isProcessing ? '#78827D' : '#FFFFFF'} />
                {isProcessing ? 'Analyzing Specimen...' : 'Run Analysis'}
              </button>
            </div>
          </div>

          {/* Expandable Advanced Options Drawer */}
          {showAdvancedSetup && (
            <div
              style={{
                marginTop: '14px',
                paddingTop: '14px',
                borderTop: '1px solid #E5E9E4',
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
                gap: '14px',
              }}
            >
              {/* Calibration setup */}
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', background: '#F5F6F2', padding: '10px 14px', borderRadius: '8px' }}>
                <div>
                  <div style={{ fontSize: '11px', fontWeight: 600, color: '#18211F' }}>Optical Scale Calibration</div>
                  <div style={{ fontSize: '11px', color: '#78827D' }}>
                    {calibrationVerified && calibrationUmPerPx ? `${calibrationUmPerPx} µm/px (Calibrated)` : 'Uncalibrated (Pixels Only)'}
                  </div>
                </div>
                <button
                  onClick={() => setShowCalibrationModal(true)}
                  style={{
                    background: '#FFFFFF',
                    border: '1px solid #E5E9E4',
                    borderRadius: '6px',
                    padding: '5px 10px',
                    fontSize: '11px',
                    fontWeight: 600,
                    cursor: 'pointer',
                  }}
                >
                  Configure
                </button>
              </div>

              {/* Min Size Gating */}
              <div style={{ background: '#F5F6F2', padding: '10px 14px', borderRadius: '8px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '11px', fontWeight: 600, marginBottom: '6px' }}>
                  <span>Minimum Feret Size:</span>
                  <span style={{ color: '#167D63' }}>{minParticleLengthUm} {calibrationVerified && calibrationUmPerPx ? 'µm' : 'px'}</span>
                </div>
                <input
                  type="range"
                  min="0"
                  max="50"
                  value={minParticleLengthUm}
                  onChange={(e) => setMinParticleLengthUm(Number(e.target.value))}
                  style={{ width: '100%', accentColor: '#167D63' }}
                />
              </div>

              {/* Confidence Preset Quick Switch */}
              <div style={{ background: '#F5F6F2', padding: '10px 14px', borderRadius: '8px' }}>
                <div style={{ fontSize: '11px', fontWeight: 600, marginBottom: '6px' }}>Operating Confidence Preset:</div>
                <div style={{ display: 'flex', gap: '6px' }}>
                  <button
                    onClick={() => setConfidenceThreshold(5)}
                    style={{
                      flex: 1,
                      background: confidenceThreshold === 5 ? '#167D63' : '#FFFFFF',
                      color: confidenceThreshold === 5 ? '#FFFFFF' : '#18211F',
                      border: '1px solid #E5E9E4',
                      borderRadius: '6px',
                      padding: '4px',
                      fontSize: '10px',
                      fontWeight: 600,
                      cursor: 'pointer',
                    }}
                  >
                    5% Conservative
                  </button>
                  <button
                    onClick={() => setConfidenceThreshold(20)}
                    style={{
                      flex: 1,
                      background: confidenceThreshold === 20 ? '#167D63' : '#FFFFFF',
                      color: confidenceThreshold === 20 ? '#FFFFFF' : '#18211F',
                      border: '1px solid #E5E9E4',
                      borderRadius: '6px',
                      padding: '4px',
                      fontSize: '10px',
                      fontWeight: 600,
                      cursor: 'pointer',
                    }}
                  >
                    20% Assisted
                  </button>
                  <button
                    onClick={() => setConfidenceThreshold(50)}
                    style={{
                      flex: 1,
                      background: confidenceThreshold === 50 ? '#167D63' : '#FFFFFF',
                      color: confidenceThreshold === 50 ? '#FFFFFF' : '#18211F',
                      border: '1px solid #E5E9E4',
                      borderRadius: '6px',
                      padding: '4px',
                      fontSize: '10px',
                      fontWeight: 600,
                      cursor: 'pointer',
                    }}
                  >
                    50% High-Precision
                  </button>
                </div>
              </div>
            </div>
          )}

          {/* Subtle Secondary Provenance String */}
          <div
            style={{
              marginTop: '10px',
              paddingTop: '8px',
              borderTop: '1px solid #EEF1EC',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              fontSize: '11px',
              color: '#78827D',
            }}
          >
            <span>
              Active Specimen: <strong style={{ color: '#18211F' }}>{activeDataset.title}</strong> &bull; Engine: <strong style={{ color: '#18211F' }}>{selectedEngine === 'neural_network' ? AVAILABLE_MODELS_DATA[selectedModelId]?.name : 'OpenCV Morphometric Baseline'}</strong> &bull; Operating Point: <strong style={{ color: '#18211F' }}>conf &ge; {(confidenceThreshold / 100).toFixed(2)}</strong>
            </span>
            <span>
              Quality Gate: <strong style={{ color: activeDataset.isRejected ? '#C94B4B' : activeDataset.requiresFieldSelection ? '#D69A36' : '#167D63' }}>{activeDataset.qualityMetrics?.quality_status || (activeDataset.isRejected ? 'ANALYSIS BLOCKED' : 'READY FOR ANALYSIS')}</strong>
            </span>
          </div>
        </section>

        {/* ─── AREA 3: SEVEN-STEP PROCESSING TIMELINE (STREAMLINED SCIENTIFIC INDICATOR) ─── */}
        <section
          style={{
            background: '#FFFFFF',
            border: '1px solid #E5E9E4',
            borderRadius: '12px',
            padding: '16px 20px',
            marginBottom: '16px',
            boxShadow: '0 1px 3px rgba(25, 45, 35, 0.02)',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '14px' }}>
            <span style={{ fontSize: '11px', fontWeight: 700, color: '#78827D', letterSpacing: '0.05em', textTransform: 'uppercase' }}>
              Automated Analysis Pipeline (7 Scientific Stages)
            </span>
            <span style={{ fontSize: '11px', color: '#78827D' }}>
              {isProcessing ? 'Analysis in progress...' : analysisResult ? `Completed in ${analysisResult.total_pipeline_time_ms || 0} ms` : 'Standby'}
            </span>
          </div>

          {/* Stepped Progress Track with Connected Nodes */}
          <div style={{ position: 'relative', display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between' }}>
            {/* 2px Background Hairline Track */}
            <div
              style={{
                position: 'absolute',
                top: '13px',
                left: '20px',
                right: '20px',
                height: '2px',
                background: '#E5E9E4',
                zIndex: 1,
              }}
            />

            {/* Filled Progress Track */}
            {activeDataset.pipelineSteps.length > 0 && (
              <div
                style={{
                  position: 'absolute',
                  top: '13px',
                  left: '20px',
                  height: '2px',
                  background: activeDataset.isRejected ? '#C94B4B' : activeDataset.requiresFieldSelection ? '#D69A36' : '#167D63',
                  width: `${Math.min(100, ((activeDataset.pipelineSteps.filter(s => s.status === 'COMPLETED' || s.status === 'PASS').length - 0.5) / 6.5) * 100)}%`,
                  zIndex: 2,
                  transition: 'width 0.4s ease',
                }}
              />
            )}

            {/* 7 Clean Numbered Nodes */}
            {[
              { index: 1, label: 'Validation', keyName: 'IMAGE VALIDATION' },
              { index: 2, label: 'Preprocessing', keyName: 'PREPROCESSING' },
              { index: 3, label: 'Detection', keyName: 'PARTICLE DETECTION' },
              { index: 4, label: 'Segmentation', keyName: 'SEGMENTATION' },
              { index: 5, label: 'Classification', keyName: 'PARTICLE CLASSIFICATION' },
              { index: 6, label: 'Measurement', keyName: 'MEASUREMENT' },
              { index: 7, label: 'Report', keyName: 'REPORT GENERATION' },
            ].map((stepDef) => {
              const stepData = activeDataset.pipelineSteps.find(s => s.step_index === stepDef.index) || {
                status: 'PENDING',
                duration_ms: 0,
              };

              const isCompleted = stepData.status === 'COMPLETED' || stepData.status === 'PASS';
              const isBlocked = stepData.status === 'BLOCKED' || stepData.status === 'FAILED' || stepData.status === 'REJECTED';
              const isReviewReq = stepData.status === 'REVIEW_REQUIRED';
              const isActive = isProcessing && !isCompleted && !isBlocked;

              let nodeBg = '#FFFFFF';
              let nodeBorder = '#E5E9E4';
              let nodeColor = '#78827D';

              if (isCompleted) {
                nodeBg = '#167D63';
                nodeBorder = '#167D63';
                nodeColor = '#FFFFFF';
              } else if (isBlocked) {
                nodeBg = '#C94B4B';
                nodeBorder = '#C94B4B';
                nodeColor = '#FFFFFF';
              } else if (isReviewReq) {
                nodeBg = '#D69A36';
                nodeBorder = '#D69A36';
                nodeColor = '#FFFFFF';
              } else if (isActive) {
                nodeBg = '#FFFFFF';
                nodeBorder = '#4779B8';
                nodeColor = '#4779B8';
              }

              const statusText = isCompleted
                ? (stepDef.index === 1 ? 'Passed' : stepDef.index === 3 ? `${filteredParticles.length} Found` : 'Completed')
                : isBlocked
                ? 'Blocked'
                : isReviewReq
                ? 'Review Req'
                : 'Pending';

              return (
                <div
                  key={stepDef.index}
                  onClick={() => setExpandedStepIndex(expandedStepIndex === stepDef.index ? null : stepDef.index)}
                  style={{
                    position: 'relative',
                    zIndex: 3,
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    cursor: 'pointer',
                    width: '13%',
                  }}
                >
                  <div
                    style={{
                      width: '26px',
                      height: '26px',
                      borderRadius: '50%',
                      background: nodeBg,
                      border: `2px solid ${nodeBorder}`,
                      color: nodeColor,
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      fontSize: '11px',
                      fontWeight: 700,
                      marginBottom: '6px',
                      transition: 'all 0.25s ease',
                      boxShadow: '0 1px 2px rgba(0,0,0,0.06)',
                    }}
                  >
                    {isCompleted ? <Check size={12} strokeWidth={3} /> : stepDef.index}
                  </div>
                  <div style={{ fontSize: '11px', fontWeight: 600, color: isCompleted || isActive ? '#18211F' : '#78827D', textAlign: 'center' }}>
                    {stepDef.label}
                  </div>
                  <div
                    style={{
                      fontSize: '9px',
                      fontWeight: 600,
                      color: isCompleted ? '#167D63' : isBlocked ? '#C94B4B' : isReviewReq ? '#D69A36' : '#78827D',
                      marginTop: '2px',
                    }}
                  >
                    {statusText}
                  </div>
                </div>
              );
            })}
          </div>

          {/* Optional Step Details Popdown */}
          {expandedStepIndex !== null && (
            <div
              style={{
                marginTop: '14px',
                padding: '10px 14px',
                background: '#F5F6F2',
                borderRadius: '8px',
                fontSize: '11px',
                color: '#18211F',
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
              }}
            >
              <span>
                <strong>Stage {expandedStepIndex}:</strong> {activeDataset.pipelineSteps.find(s => s.step_index === expandedStepIndex)?.details?.status_note || JSON.stringify(activeDataset.pipelineSteps.find(s => s.step_index === expandedStepIndex)?.details || { status: 'Pending execution' })}
              </span>
              <button
                onClick={() => setExpandedStepIndex(null)}
                style={{ background: 'transparent', border: 'none', color: '#78827D', cursor: 'pointer', fontSize: '11px' }}
              >
                &times; Close
              </button>
            </div>
          )}
        </section>

        {/* ─── REJECTION ALERT (IF IMAGE DISQUALIFIED) ─── */}
        {activeDataset.isRejected && (
          <div
            style={{
              background: '#FFFFFF',
              border: '1px solid #C94B4B',
              borderRadius: '12px',
              padding: '16px 20px',
              marginBottom: '16px',
              display: 'flex',
              alignItems: 'flex-start',
              gap: '14px',
            }}
          >
            <AlertTriangle size={20} color="#C94B4B" style={{ flexShrink: 0, marginTop: '2px' }} />
            <div>
              <div style={{ fontSize: '13px', fontWeight: 700, color: '#C94B4B', marginBottom: '4px' }}>
                ANALYSIS BLOCKED: Image Disqualified by Scientific Quality Gate
              </div>
              <div style={{ fontSize: '12px', color: '#18211F', lineHeight: 1.5 }}>
                {activeDataset.rejectionReason || 'The uploaded sample does not meet microscopy resolution, contrast, or focus criteria.'}
              </div>
              <div style={{ fontSize: '11px', color: '#78827D', marginTop: '6px' }}>
                Scientific Safeguard: Quantitative microplastic inference is strictly inhibited on out-of-distribution or corrupted fields to prevent spurious false detections.
              </div>
            </div>
          </div>
        )}

        {/* ─── COMPOSITE IMAGE SELECTION BANNER ─── */}
        {activeDataset.requiresFieldSelection && (
          <div
            style={{
              background: '#FFFFFF',
              border: '1px solid #D69A36',
              borderRadius: '12px',
              padding: '16px 20px',
              marginBottom: '16px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              flexWrap: 'wrap',
              gap: '14px',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
              <Layers size={20} color="#D69A36" />
              <div>
                <div style={{ fontSize: '13px', fontWeight: 700, color: '#D69A36' }}>
                  Composite Multi-Panel Image Detected &bull; Single-Field Selection Required
                </div>
                <div style={{ fontSize: '12px', color: '#18211F' }}>
                  {activeDataset.compositeReason || 'Dividing seam or multi-panel aspect ratio detected. Analysis must be performed on one isolated field of view.'}
                </div>
              </div>
            </div>
            <button
              onClick={() => setShowRegionSelectModal(true)}
              style={{
                background: '#D69A36',
                color: '#FFFFFF',
                border: 'none',
                borderRadius: '8px',
                padding: '8px 16px',
                fontSize: '12px',
                fontWeight: 600,
                cursor: 'pointer',
              }}
            >
              Select Single Field of View &rarr;
            </button>
          </div>
        )}

        {/* ─── MAIN WORKSTATION: LEFT 70% CANVAS + RIGHT 30% INSPECTOR ─── */}
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: '70% calc(30% - 16px)',
            gap: '16px',
            marginBottom: '20px',
          }}
        >
          {/* ─── LEFT: MICROSCOPY VIEWPORT (~70%) ─── */}
          <div
            style={{
              background: '#FFFFFF',
              border: '1px solid #E5E9E4',
              borderRadius: '12px',
              overflow: 'hidden',
              display: 'flex',
              flexDirection: 'column',
              boxShadow: '0 1px 3px rgba(25, 45, 35, 0.02)',
              position: 'relative',
              minHeight: '560px',
            }}
          >
            {/* Minimal Floating Glass Control Bar */}
            <div
              style={{
                position: 'absolute',
                top: '14px',
                left: '50%',
                transform: 'translateX(-50%)',
                zIndex: 20,
                background: 'rgba(255, 255, 255, 0.90)',
                backdropFilter: 'blur(10px)',
                WebkitBackdropFilter: 'blur(10px)',
                border: '1px solid #E5E9E4',
                borderRadius: '30px',
                padding: '4px 14px',
                display: 'flex',
                alignItems: 'center',
                gap: '10px',
                boxShadow: '0 2px 8px rgba(25, 45, 35, 0.08)',
              }}
            >
              {/* Overlay Toggles */}
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '11px', fontWeight: 600 }}>
                <label style={{ display: 'flex', alignItems: 'center', gap: '4px', cursor: 'pointer' }}>
                  <input
                    type="checkbox"
                    checked={overlays.boxes}
                    onChange={(e) => setOverlays({ ...overlays, boxes: e.target.checked })}
                    style={{ accentColor: '#167D63' }}
                  />
                  Boxes
                </label>
                <label style={{ display: 'flex', alignItems: 'center', gap: '4px', cursor: 'pointer' }}>
                  <input
                    type="checkbox"
                    checked={overlays.labels}
                    onChange={(e) => setOverlays({ ...overlays, labels: e.target.checked })}
                    style={{ accentColor: '#167D63' }}
                  />
                  Labels
                </label>
                <label style={{ display: 'flex', alignItems: 'center', gap: '4px', cursor: 'pointer' }}>
                  <input
                    type="checkbox"
                    checked={overlays.centroids}
                    onChange={(e) => setOverlays({ ...overlays, centroids: e.target.checked })}
                    style={{ accentColor: '#167D63' }}
                  />
                  Crosshairs
                </label>
              </div>

              <div style={{ width: '1px', height: '14px', background: '#E5E9E4' }} />

              {/* Tools */}
              <button
                onClick={() => setCaliperActive(!caliperActive)}
                style={{
                  background: caliperActive ? '#167D63' : 'transparent',
                  color: caliperActive ? '#FFFFFF' : '#18211F',
                  border: 'none',
                  borderRadius: '14px',
                  padding: '3px 8px',
                  fontSize: '11px',
                  fontWeight: 600,
                  cursor: 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '4px',
                }}
              >
                <Ruler size={12} /> Caliper
              </button>

              <button
                onClick={() => setAnnotateActive(!annotateActive)}
                style={{
                  background: annotateActive ? '#4779B8' : 'transparent',
                  color: annotateActive ? '#FFFFFF' : '#18211F',
                  border: 'none',
                  borderRadius: '14px',
                  padding: '3px 8px',
                  fontSize: '11px',
                  fontWeight: 600,
                  cursor: 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '4px',
                }}
              >
                <Tag size={12} /> Annotate
              </button>

              <div style={{ width: '1px', height: '14px', background: '#E5E9E4' }} />

              {/* Zoom Controls */}
              <div style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                <button
                  onClick={() => setZoomLevel(Math.max(25, zoomLevel - 15))}
                  style={{ background: 'transparent', border: 'none', padding: '2px', cursor: 'pointer', color: '#18211F' }}
                >
                  <ZoomOut size={13} />
                </button>
                <span style={{ fontSize: '11px', fontWeight: 600, minWidth: '34px', textAlign: 'center' }}>
                  {zoomLevel}%
                </span>
                <button
                  onClick={() => setZoomLevel(Math.min(400, zoomLevel + 15))}
                  style={{ background: 'transparent', border: 'none', padding: '2px', cursor: 'pointer', color: '#18211F' }}
                >
                  <ZoomIn size={13} />
                </button>
                <button
                  onClick={() => { setZoomLevel(100); setPanOffset({ x: 0, y: 0 }); }}
                  style={{ background: 'transparent', border: 'none', padding: '2px 6px', fontSize: '10px', fontWeight: 600, color: '#78827D', cursor: 'pointer' }}
                >
                  Reset
                </button>
              </div>
            </div>

            {/* Interactive Canvas Viewport */}
            <div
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
                ref={canvasRef}
                onMouseDown={handleMouseDown}
                onMouseMove={handleMouseMove}
                onMouseUp={handleMouseUp}
                style={{
                  display: 'block',
                  cursor: caliperActive || annotateActive ? 'crosshair' : 'default',
                  maxWidth: '100%',
                  maxHeight: '100%',
                  imageRendering: 'auto',
                }}
              />
            </div>

            {/* Viewport Footer Bar */}
            <div
              style={{
                padding: '8px 16px',
                background: '#FFFFFF',
                borderTop: '1px solid #E5E9E4',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                fontSize: '11px',
                color: '#78827D',
              }}
            >
              <span>
                Viewport: {activeDataset.qualityMetrics?.width || 0} &times; {activeDataset.qualityMetrics?.height || 0} px ({activeDataset.qualityMetrics?.megapixels || '0.00'} MP)
              </span>
              <span>
                Scale: {calibrationVerified && calibrationUmPerPx ? `${calibrationUmPerPx} µm/px` : 'Uncalibrated (px only)'}
              </span>
              <span>
                Suspected Candidates: <strong style={{ color: '#167D63' }}>{filteredParticles.length}</strong>
              </span>
            </div>
          </div>

          {/* ─── RIGHT: CONTEXTUAL ANALYSIS INSPECTOR (~30%) ─── */}
          <aside
            style={{
              background: '#FFFFFF',
              border: '1px solid #E5E9E4',
              borderRadius: '12px',
              padding: '16px',
              boxShadow: '0 1px 3px rgba(25, 45, 35, 0.02)',
              display: 'flex',
              flexDirection: 'column',
              gap: '12px',
              overflowY: 'auto',
              maxHeight: '680px',
            }}
          >
            {/* Collapsible Section 1: Detection Settings */}
            <div style={{ borderBottom: '1px solid #EEF1EC', paddingBottom: '10px' }}>
              <button
                onClick={() => setInspectorOpen({ ...inspectorOpen, detection: !inspectorOpen.detection })}
                style={{
                  width: '100%',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  background: 'none',
                  border: 'none',
                  fontSize: '12px',
                  fontWeight: 700,
                  color: '#18211F',
                  cursor: 'pointer',
                  padding: '4px 0',
                }}
              >
                <span>Detection Thresholds</span>
                <ChevronDown size={14} style={{ transform: inspectorOpen.detection ? 'rotate(0deg)' : 'rotate(-90deg)', transition: 'transform 0.2s' }} />
              </button>

              {inspectorOpen.detection && (
                <div style={{ marginTop: '10px', display: 'flex', flexDirection: 'column', gap: '10px' }}>
                  <div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '11px', marginBottom: '4px' }}>
                      <span style={{ color: '#78827D' }}>Operating Confidence:</span>
                      <strong style={{ color: '#167D63' }}>{confidenceThreshold}% ({(confidenceThreshold / 100).toFixed(2)})</strong>
                    </div>
                    <input
                      type="range"
                      min="1"
                      max="99"
                      value={confidenceThreshold}
                      onChange={(e) => setConfidenceThreshold(Number(e.target.value))}
                      style={{ width: '100%', accentColor: '#167D63' }}
                    />
                    <div style={{ display: 'flex', gap: '4px', marginTop: '6px' }}>
                      <button
                        onClick={() => setConfidenceThreshold(5)}
                        style={{
                          flex: 1,
                          fontSize: '10px',
                          fontWeight: 600,
                          padding: '3px',
                          borderRadius: '4px',
                          border: '1px solid #E5E9E4',
                          background: confidenceThreshold === 5 ? '#167D63' : '#F5F6F2',
                          color: confidenceThreshold === 5 ? '#FFFFFF' : '#18211F',
                          cursor: 'pointer',
                        }}
                      >
                        5% (v3 Ref)
                      </button>
                      <button
                        onClick={() => setConfidenceThreshold(20)}
                        style={{
                          flex: 1,
                          fontSize: '10px',
                          fontWeight: 600,
                          padding: '3px',
                          borderRadius: '4px',
                          border: '1px solid #E5E9E4',
                          background: confidenceThreshold === 20 ? '#167D63' : '#F5F6F2',
                          color: confidenceThreshold === 20 ? '#FFFFFF' : '#18211F',
                          cursor: 'pointer',
                        }}
                      >
                        20% (P2 GPU)
                      </button>
                      <button
                        onClick={() => setConfidenceThreshold(50)}
                        style={{
                          flex: 1,
                          fontSize: '10px',
                          fontWeight: 600,
                          padding: '3px',
                          borderRadius: '4px',
                          border: '1px solid #E5E9E4',
                          background: confidenceThreshold === 50 ? '#167D63' : '#F5F6F2',
                          color: confidenceThreshold === 50 ? '#FFFFFF' : '#18211F',
                          cursor: 'pointer',
                        }}
                      >
                        50% (High-P)
                      </button>
                    </div>
                  </div>

                  <div style={{ fontSize: '10px', color: '#78827D', lineHeight: 1.4 }}>
                    Note: Confidence represents raw model output activation, not a calibrated Bayesian posterior probability.
                  </div>
                </div>
              )}
            </div>

            {/* Collapsible Section 2: Selected Particle Inspector */}
            <div style={{ borderBottom: '1px solid #EEF1EC', paddingBottom: '10px' }}>
              <button
                onClick={() => setInspectorOpen({ ...inspectorOpen, particle: !inspectorOpen.particle })}
                style={{
                  width: '100%',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  background: 'none',
                  border: 'none',
                  fontSize: '12px',
                  fontWeight: 700,
                  color: '#18211F',
                  cursor: 'pointer',
                  padding: '4px 0',
                }}
              >
                <span>Selected Particle Metrology</span>
                <ChevronDown size={14} style={{ transform: inspectorOpen.particle ? 'rotate(0deg)' : 'rotate(-90deg)', transition: 'transform 0.2s' }} />
              </button>

              {inspectorOpen.particle && (
                <div style={{ marginTop: '10px' }}>
                  {selectedParticle ? (
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
                      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                        <div>
                          <span style={{ fontSize: '13px', fontWeight: 700, color: '#18211F' }}>
                            {selectedParticle.id}
                          </span>
                          <span
                            style={{
                              marginLeft: '8px',
                              padding: '2px 8px',
                              borderRadius: '4px',
                              fontSize: '10px',
                              fontWeight: 700,
                              background: 'rgba(22, 125, 99, 0.1)',
                              color: '#167D63',
                            }}
                          >
                            {selectedParticle.class}
                          </span>
                        </div>
                        <span style={{ fontSize: '11px', color: '#78827D', fontWeight: 600 }}>
                          {Math.round(selectedParticle.confidence * 100)}% conf
                        </span>
                      </div>

                      {/* Particle Review Status Banner */}
                      <div
                        style={{
                          background: selectedParticle.human_status === 'CONFIRMED'
                            ? 'rgba(22, 125, 99, 0.08)'
                            : selectedParticle.human_status === 'REJECTED'
                            ? 'rgba(201, 75, 75, 0.08)'
                            : selectedParticle.morphology_review_status === 'MORPHOLOGY REVIEW REQUIRED'
                            ? 'rgba(214, 154, 54, 0.1)'
                            : '#F5F6F2',
                          border: `1px solid ${
                            selectedParticle.human_status === 'CONFIRMED'
                              ? 'rgba(22, 125, 99, 0.2)'
                              : selectedParticle.human_status === 'REJECTED'
                              ? 'rgba(201, 75, 75, 0.2)'
                              : selectedParticle.morphology_review_status === 'MORPHOLOGY REVIEW REQUIRED'
                              ? 'rgba(214, 154, 54, 0.3)'
                              : '#E5E9E4'
                          }`,
                          borderRadius: '6px',
                          padding: '6px 10px',
                          fontSize: '10px',
                          fontWeight: 600,
                          color: selectedParticle.human_status === 'CONFIRMED'
                            ? '#167D63'
                            : selectedParticle.human_status === 'REJECTED'
                            ? '#C94B4B'
                            : selectedParticle.morphology_review_status === 'MORPHOLOGY REVIEW REQUIRED'
                            ? '#D69A36'
                            : '#78827D',
                        }}
                      >
                        {selectedParticle.human_status === 'CONFIRMED'
                          ? 'CONFIRMED BY HUMAN REVIEW'
                          : selectedParticle.human_status === 'REJECTED'
                          ? 'REJECTED (FALSE POSITIVE)'
                          : selectedParticle.morphology_review_status || 'READY FOR OPERATOR REVIEW'}
                      </div>

                      {/* Morphometrics Grid */}
                      <div
                        style={{
                          display: 'grid',
                          gridTemplateColumns: '1fr 1fr',
                          gap: '6px',
                          fontSize: '11px',
                          background: '#F5F6F2',
                          padding: '8px 10px',
                          borderRadius: '8px',
                        }}
                      >
                        <div>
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
                        </div>
                      </div>

                      {/* Human-in-the-loop Review Controls */}
                      <div style={{ display: 'flex', gap: '6px' }}>
                        <button
                          onClick={() => handleFeedback('confirmed', selectedParticle)}
                          style={{
                            flex: 1,
                            background: '#167D63',
                            color: '#FFFFFF',
                            border: 'none',
                            borderRadius: '6px',
                            padding: '6px',
                            fontSize: '11px',
                            fontWeight: 600,
                            cursor: 'pointer',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            gap: '4px',
                          }}
                        >
                          <Check size={12} /> Confirm
                        </button>
                        <button
                          onClick={() => handleFeedback('rejected', selectedParticle)}
                          style={{
                            flex: 1,
                            background: '#FFFFFF',
                            color: '#C94B4B',
                            border: '1px solid #C94B4B',
                            borderRadius: '6px',
                            padding: '6px',
                            fontSize: '11px',
                            fontWeight: 600,
                            cursor: 'pointer',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            gap: '4px',
                          }}
                        >
                          <X size={12} /> Reject FP
                        </button>
                        <button
                          onClick={() => handleFeedback('uncertain', selectedParticle)}
                          style={{
                            flex: 1,
                            background: '#FFFFFF',
                            color: '#D69A36',
                            border: '1px solid #D69A36',
                            borderRadius: '6px',
                            padding: '6px',
                            fontSize: '11px',
                            fontWeight: 600,
                            cursor: 'pointer',
                          }}
                        >
                          Uncertain
                        </button>
                      </div>

                      {/* Reclassify Dropdown */}
                      <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                        <span style={{ fontSize: '10px', color: '#78827D', fontWeight: 600 }}>Reclassify:</span>
                        <select
                          value=""
                          onChange={(e) => {
                            if (e.target.value) handleFeedback('reclassified', selectedParticle, e.target.value);
                          }}
                          style={{
                            flex: 1,
                            background: '#F5F6F2',
                            border: '1px solid #E5E9E4',
                            borderRadius: '6px',
                            padding: '4px 8px',
                            fontSize: '11px',
                            color: '#18211F',
                            cursor: 'pointer',
                          }}
                        >
                          <option value="">Select Category...</option>
                          <option value="Fibre">Fibre (Canonical 0)</option>
                          <option value="Fragment">Fragment (Canonical 1)</option>
                          <option value="Film">Film (Canonical 2)</option>
                          <option value="Pellet">Pellet (Canonical 3)</option>
                        </select>
                      </div>
                    </div>
                  ) : (
                    <div style={{ fontSize: '11px', color: '#78827D', textAlign: 'center', padding: '16px 8px' }}>
                      Click any particle on the canvas or table to inspect details and record human review decisions.
                    </div>
                  )}
                </div>
              )}
            </div>

            {/* Collapsible Section 3: Active Model */}
            <div style={{ borderBottom: '1px solid #EEF1EC', paddingBottom: '10px' }}>
              <button
                onClick={() => setInspectorOpen({ ...inspectorOpen, model: !inspectorOpen.model })}
                style={{
                  width: '100%',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  background: 'none',
                  border: 'none',
                  fontSize: '12px',
                  fontWeight: 700,
                  color: '#18211F',
                  cursor: 'pointer',
                  padding: '4px 0',
                }}
              >
                <span>Active Model Identity</span>
                <ChevronDown size={14} style={{ transform: inspectorOpen.model ? 'rotate(0deg)' : 'rotate(-90deg)', transition: 'transform 0.2s' }} />
              </button>

              {inspectorOpen.model && (
                <div style={{ marginTop: '10px', fontSize: '11px', display: 'flex', flexDirection: 'column', gap: '4px', background: '#F5F6F2', padding: '10px', borderRadius: '8px' }}>
                  <div><strong>Checkpoint:</strong> {AVAILABLE_MODELS_DATA[selectedModelId]?.name}</div>
                  <div><strong>Architecture:</strong> {AVAILABLE_MODELS_DATA[selectedModelId]?.arch}</div>
                  <div><strong>Role:</strong> {AVAILABLE_MODELS_DATA[selectedModelId]?.role}</div>
                  <div style={{ wordBreak: 'break-all', fontSize: '10px', color: '#78827D' }}>
                    <strong>SHA-256:</strong> {AVAILABLE_MODELS_DATA[selectedModelId]?.sha256?.substring(0, 24)}...
                  </div>
                </div>
              )}
            </div>

            {/* Collapsible Section 4: Image Quality Diagnostics */}
            <div>
              <button
                onClick={() => setInspectorOpen({ ...inspectorOpen, quality: !inspectorOpen.quality })}
                style={{
                  width: '100%',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  background: 'none',
                  border: 'none',
                  fontSize: '12px',
                  fontWeight: 700,
                  color: '#18211F',
                  cursor: 'pointer',
                  padding: '4px 0',
                }}
              >
                <span>Quality Gate Diagnostics</span>
                <ChevronDown size={14} style={{ transform: inspectorOpen.quality ? 'rotate(0deg)' : 'rotate(-90deg)', transition: 'transform 0.2s' }} />
              </button>

              {inspectorOpen.quality && (
                <div style={{ marginTop: '10px', fontSize: '11px', display: 'flex', flexDirection: 'column', gap: '6px', background: '#F5F6F2', padding: '10px', borderRadius: '8px' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                    <span style={{ color: '#78827D' }}>Quality Status:</span>
                    <strong style={{ color: activeDataset.isRejected ? '#C94B4B' : activeDataset.requiresFieldSelection ? '#D69A36' : '#167D63' }}>
                      {activeDataset.qualityMetrics?.quality_status || 'READY FOR ANALYSIS'}
                    </strong>
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                    <span style={{ color: '#78827D' }}>Focus Sharpness:</span>
                    <strong>{activeDataset.qualityMetrics?.laplacian_variance || 0} ({activeDataset.qualityMetrics?.sharpness_status || 'Normal'})</strong>
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                    <span style={{ color: '#78827D' }}>Contrast Score:</span>
                    <strong>{activeDataset.qualityMetrics?.contrast_score || 0} ({activeDataset.qualityMetrics?.contrast_status || 'Normal'})</strong>
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                    <span style={{ color: '#78827D' }}>Mean Luminance:</span>
                    <strong>{activeDataset.qualityMetrics?.mean_luminance || 0} / 255</strong>
                  </div>
                </div>
              )}
            </div>
          </aside>
        </div>

        {/* ─── PART D: RESULTS EXPERIENCE (BELOW WORKSPACE) ─── */}
        <section
          style={{
            background: '#FFFFFF',
            border: '1px solid #E5E9E4',
            borderRadius: '12px',
            padding: '20px',
            marginBottom: '20px',
            boxShadow: '0 1px 3px rgba(25, 45, 35, 0.02)',
          }}
        >
          {/* Section Header */}
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px' }}>
            <div>
              <h2 style={{ fontSize: '15px', fontWeight: 700, color: '#18211F', margin: 0 }}>
                Analysis Results & Suspected Particle Inventory
              </h2>
              <div style={{ fontSize: '12px', color: '#78827D', marginTop: '2px' }}>
                Suspected microplastics identified via optical stereomicroscopy and deep learning inference
              </div>
            </div>

            {filteredParticles.length > 0 && (
              <div style={{ display: 'flex', gap: '8px' }}>
                <button
                  onClick={handleExportCsv}
                  style={{
                    background: '#FFFFFF',
                    border: '1px solid #E5E9E4',
                    borderRadius: '6px',
                    padding: '5px 12px',
                    fontSize: '11px',
                    fontWeight: 600,
                    color: '#18211F',
                    cursor: 'pointer',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '4px',
                  }}
                >
                  <Download size={12} /> CSV
                </button>
                <button
                  onClick={handleExportCoco}
                  style={{
                    background: '#FFFFFF',
                    border: '1px solid #E5E9E4',
                    borderRadius: '6px',
                    padding: '5px 12px',
                    fontSize: '11px',
                    fontWeight: 600,
                    color: '#18211F',
                    cursor: 'pointer',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '4px',
                  }}
                >
                  <Download size={12} /> COCO JSON
                </button>
                <button
                  onClick={handleDownloadAnnotatedImage}
                  style={{
                    background: '#FFFFFF',
                    border: '1px solid #E5E9E4',
                    borderRadius: '6px',
                    padding: '5px 12px',
                    fontSize: '11px',
                    fontWeight: 600,
                    color: '#18211F',
                    cursor: 'pointer',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '4px',
                  }}
                >
                  <Download size={12} /> PNG Overlay
                </button>
              </div>
            )}
          </div>

          {/* 4 Sleek KPI Metric Cards (PART D #1) */}
          {(() => {
            const confirmedCount = filteredParticles.filter(p => p.human_status === 'CONFIRMED' || (p.reviewed && p.is_confirmed)).length;
            const rejectedCount = filteredParticles.filter(p => p.human_status === 'REJECTED').length;
            const requiresReviewCount = filteredParticles.filter(p => p.human_status !== 'CONFIRMED' && p.human_status !== 'REJECTED').length;

            return (
              <div
                style={{
                  display: 'grid',
                  gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
                  gap: '12px',
                  marginBottom: '16px',
                }}
              >
                {/* 1. Candidate Detections */}
                <div style={{ background: '#F5F6F2', border: '1px solid #E5E9E4', borderRadius: '10px', padding: '12px 16px' }}>
                  <div style={{ fontSize: '11px', fontWeight: 600, color: '#78827D', textTransform: 'uppercase' }}>Candidate Detections</div>
                  <div style={{ display: 'flex', alignItems: 'baseline', gap: '6px', marginTop: '4px' }}>
                    <span style={{ fontSize: '26px', fontWeight: 800, color: '#167D63' }}>
                      {filteredParticles.length}
                    </span>
                    <span style={{ fontSize: '11px', color: '#78827D' }}>AI candidates</span>
                  </div>
                </div>

                {/* 2. Confirmed by Human Review */}
                <div style={{ background: '#F5F6F2', border: '1px solid #E5E9E4', borderRadius: '10px', padding: '12px 16px' }}>
                  <div style={{ fontSize: '11px', fontWeight: 600, color: '#78827D', textTransform: 'uppercase' }}>Confirmed by Human Review</div>
                  <div style={{ display: 'flex', alignItems: 'baseline', gap: '6px', marginTop: '4px' }}>
                    <span style={{ fontSize: '26px', fontWeight: 800, color: '#18211F' }}>
                      {confirmedCount}
                    </span>
                    <span style={{ fontSize: '11px', color: '#78827D' }}>biologist verified</span>
                  </div>
                </div>

                {/* 3. Requires Review */}
                <div style={{ background: '#F5F6F2', border: '1px solid #E5E9E4', borderRadius: '10px', padding: '12px 16px' }}>
                  <div style={{ fontSize: '11px', fontWeight: 600, color: '#78827D', textTransform: 'uppercase' }}>Requires Review</div>
                  <div style={{ display: 'flex', alignItems: 'baseline', gap: '6px', marginTop: '4px' }}>
                    <span style={{ fontSize: '26px', fontWeight: 800, color: '#D69A36' }}>
                      {requiresReviewCount}
                    </span>
                    <span style={{ fontSize: '11px', color: '#78827D' }}>unconfirmed</span>
                  </div>
                </div>

                {/* 4. Rejected False Positives */}
                <div style={{ background: '#F5F6F2', border: '1px solid #E5E9E4', borderRadius: '10px', padding: '12px 16px' }}>
                  <div style={{ fontSize: '11px', fontWeight: 600, color: '#78827D', textTransform: 'uppercase' }}>Rejected False Positives</div>
                  <div style={{ display: 'flex', alignItems: 'baseline', gap: '6px', marginTop: '4px' }}>
                    <span style={{ fontSize: '26px', fontWeight: 800, color: '#C94B4B' }}>
                      {rejectedCount}
                    </span>
                    <span style={{ fontSize: '11px', color: '#78827D' }}>excluded artifacts</span>
                  </div>
                </div>
              </div>
            );
          })()}

          {/* Morphology Distribution Horizontal Segmented Bar (PART D #2) */}
          {filteredParticles.length > 0 && (() => {
            const counts = { Fibre: 0, Fragment: 0, Film: 0, Pellet: 0 };
            filteredParticles.forEach((p) => {
              if (counts[p.class] !== undefined) counts[p.class]++;
              else counts.Fragment++;
            });
            const total = filteredParticles.length;
            const fibrePct = Math.round((counts.Fibre / total) * 100);
            const fragmentPct = Math.round((counts.Fragment / total) * 100);
            const filmPct = Math.round((counts.Film / total) * 100);
            const pelletPct = Math.round((counts.Pellet / total) * 100);

            return (
              <div
                style={{
                  background: '#F5F6F2',
                  border: '1px solid #E5E9E4',
                  borderRadius: '10px',
                  padding: '12px 16px',
                  marginBottom: '16px',
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
                  <span style={{ fontSize: '11px', fontWeight: 700, color: '#18211F' }}>
                    AI-Assigned Morphology Candidates (Pre-Review)
                  </span>
                  <span style={{ fontSize: '11px', color: '#78827D' }}>
                    Total Evaluated: {total} particles
                  </span>
                </div>

                {/* Horizontal Bar */}
                <div style={{ display: 'flex', height: '10px', borderRadius: '5px', overflow: 'hidden', background: '#E5E9E4' }}>
                  {fibrePct > 0 && <div style={{ width: `${fibrePct}%`, background: '#167D63' }} title={`Fibre: ${counts.Fibre} (${fibrePct}%)`} />}
                  {fragmentPct > 0 && <div style={{ width: `${fragmentPct}%`, background: '#4779B8' }} title={`Fragment: ${counts.Fragment} (${fragmentPct}%)`} />}
                  {filmPct > 0 && <div style={{ width: `${filmPct}%`, background: '#D69A36' }} title={`Film: ${counts.Film} (${filmPct}%)`} />}
                  {pelletPct > 0 && <div style={{ width: `${pelletPct}%`, background: '#8B5CF6' }} title={`Pellet: ${counts.Pellet} (${pelletPct}%)`} />}
                </div>

                {/* Legend */}
                <div style={{ display: 'flex', gap: '16px', marginTop: '8px', fontSize: '11px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '5px' }}>
                    <span style={{ width: '8px', height: '8px', borderRadius: '2px', background: '#167D63' }} />
                    <span>Fibre ({counts.Fibre}) &bull; {fibrePct}%</span>
                  </div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '5px' }}>
                    <span style={{ width: '8px', height: '8px', borderRadius: '2px', background: '#4779B8' }} />
                    <span>Fragment ({counts.Fragment}) &bull; {fragmentPct}%</span>
                  </div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '5px' }}>
                    <span style={{ width: '8px', height: '8px', borderRadius: '2px', background: '#D69A36' }} />
                    <span>Film ({counts.Film}) &bull; {filmPct}%</span>
                  </div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '5px' }}>
                    <span style={{ width: '8px', height: '8px', borderRadius: '2px', background: '#8B5CF6' }} />
                    <span>Pellet ({counts.Pellet}) &bull; {pelletPct}%</span>
                  </div>
                </div>
              </div>
            );
          })()}

          {/* ZERO DETECTIONS STATE (PART D #5) */}
          {filteredParticles.length === 0 ? (
            <div
              style={{
                background: '#F5F6F2',
                border: '1px solid #E5E9E4',
                borderRadius: '10px',
                padding: '28px',
                textAlign: 'center',
              }}
            >
              <div style={{ fontSize: '14px', fontWeight: 700, color: '#18211F', marginBottom: '6px' }}>
                NO CANDIDATE PARTICLES DETECTED AT CURRENT SETTINGS
              </div>
              <div style={{ fontSize: '12px', color: '#78827D', maxWidth: '640px', margin: '0 auto 16px', lineHeight: 1.5 }}>
                No candidate features met the operating threshold (Confidence &ge; {confidenceThreshold}% and Min Size &ge; {minParticleLengthUm} {calibrationVerified && calibrationUmPerPx ? 'µm' : 'px'}). Note: Optical non-detection does not establish that the membrane is particle-free.
              </div>

              {/* Filtering Diagnostic Numbers */}
              <div
                style={{
                  display: 'inline-flex',
                  gap: '24px',
                  background: '#FFFFFF',
                  border: '1px solid #E5E9E4',
                  borderRadius: '8px',
                  padding: '12px 24px',
                  fontSize: '11px',
                }}
              >
                <div>
                  <div style={{ color: '#78827D' }}>Raw Candidates:</div>
                  <strong style={{ fontSize: '14px', color: '#18211F' }}>{activeDataset.diagnosticBreakdown?.raw_candidates || 0}</strong>
                </div>
                <div>
                  <div style={{ color: '#78827D' }}>Filtered by Confidence:</div>
                  <strong style={{ fontSize: '14px', color: '#D69A36' }}>{activeDataset.diagnosticBreakdown?.removed_by_confidence || 0}</strong>
                </div>
                <div>
                  <div style={{ color: '#78827D' }}>Filtered by Size/Bounds:</div>
                  <strong style={{ fontSize: '14px', color: '#C94B4B' }}>{activeDataset.diagnosticBreakdown?.removed_by_size || 0}</strong>
                </div>
                <div>
                  <div style={{ color: '#78827D' }}>Quality Status:</div>
                  <strong style={{ fontSize: '14px', color: '#167D63' }}>{activeDataset.qualityMetrics?.quality_status || 'READY FOR ANALYSIS'}</strong>
                </div>
              </div>
            </div>
          ) : (
            /* PARTICLE INVENTORY TABLE (PART D #3) */
            <div>
              {/* Table Toolbar */}
              <div
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  flexWrap: 'wrap',
                  gap: '10px',
                  marginBottom: '12px',
                }}
              >
                {/* Category Pills */}
                <div style={{ display: 'flex', gap: '6px' }}>
                  {['ALL', 'Fibre', 'Fragment', 'Film', 'Pellet'].map((cat) => (
                    <button
                      key={cat}
                      onClick={() => setCategoryFilter(cat)}
                      style={{
                        background: categoryFilter === cat ? '#167D63' : '#F5F6F2',
                        color: categoryFilter === cat ? '#FFFFFF' : '#18211F',
                        border: '1px solid #E5E9E4',
                        borderRadius: '6px',
                        padding: '4px 10px',
                        fontSize: '11px',
                        fontWeight: 600,
                        cursor: 'pointer',
                      }}
                    >
                      {cat}
                    </button>
                  ))}
                </div>

                {/* Search */}
                <input
                  type="text"
                  placeholder="Search particle ID or category..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  style={{
                    background: '#F5F6F2',
                    border: '1px solid #E5E9E4',
                    borderRadius: '6px',
                    padding: '5px 10px',
                    fontSize: '11px',
                    width: '220px',
                    outline: 'none',
                  }}
                />
              </div>

              {/* Inventory Table */}
              <div style={{ overflowX: 'auto', border: '1px solid #E5E9E4', borderRadius: '8px' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '11px', textAlign: 'left' }}>
                  <thead>
                    <tr style={{ background: '#F5F6F2', borderBottom: '1px solid #E5E9E4', color: '#78827D' }}>
                      <th style={{ padding: '8px 12px', fontWeight: 600 }}>ID</th>
                      <th style={{ padding: '8px 12px', fontWeight: 600 }}>Predicted Morphology</th>
                      <th style={{ padding: '8px 12px', fontWeight: 600 }}>Confidence</th>
                      <th style={{ padding: '8px 12px', fontWeight: 600 }}>Feret Length</th>
                      <th style={{ padding: '8px 12px', fontWeight: 600 }}>Feret Width</th>
                      <th style={{ padding: '8px 12px', fontWeight: 600 }}>Area</th>
                      <th style={{ padding: '8px 12px', fontWeight: 600 }}>Review Status</th>
                      <th style={{ padding: '8px 12px', fontWeight: 600, textAlign: 'right' }}>Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filteredParticles
                      .filter((p) => {
                        if (categoryFilter !== 'ALL' && p.class !== categoryFilter) return false;
                        if (searchQuery && !p.id.toLowerCase().includes(searchQuery.toLowerCase()) && !p.class.toLowerCase().includes(searchQuery.toLowerCase())) return false;
                        return true;
                      })
                      .map((p, idx) => {
                        const isSelected = selectedParticle?.id === p.id;
                        return (
                          <tr
                            key={p.id || idx}
                            onClick={() => setSelectedParticleId(p.id)}
                            style={{
                              background: isSelected ? 'rgba(22, 125, 99, 0.05)' : idx % 2 === 0 ? '#FFFFFF' : '#FAFBF9',
                              borderBottom: '1px solid #EEF1EC',
                              cursor: 'pointer',
                            }}
                          >
                            <td style={{ padding: '8px 12px', fontWeight: 700, color: '#18211F' }}>{p.id}</td>
                            <td style={{ padding: '8px 12px' }}>
                              <span
                                style={{
                                  padding: '2px 6px',
                                  borderRadius: '4px',
                                  fontSize: '10px',
                                  fontWeight: 600,
                                  background: p.class === 'Fibre' ? 'rgba(22, 125, 99, 0.1)' : p.class === 'Fragment' ? 'rgba(71, 121, 184, 0.1)' : p.class === 'Film' ? 'rgba(214, 154, 54, 0.1)' : 'rgba(139, 92, 246, 0.1)',
                                  color: p.class === 'Fibre' ? '#167D63' : p.class === 'Fragment' ? '#4779B8' : p.class === 'Film' ? '#D69A36' : '#8B5CF6',
                                }}
                              >
                                {p.class}
                              </span>
                            </td>
                            <td style={{ padding: '8px 12px', color: '#18211F' }}>{Math.round(p.confidence * 100)}%</td>
                            <td style={{ padding: '8px 12px' }}>{p.length_um ? `${p.length_um.toFixed(1)} µm` : `${Math.round(p.feret_px || 0)} px`}</td>
                            <td style={{ padding: '8px 12px' }}>{p.width_um ? `${p.width_um.toFixed(1)} µm` : `${Math.round(p.width_px || 0)} px`}</td>
                            <td style={{ padding: '8px 12px' }}>{p.area_um2 ? `${p.area_um2.toFixed(1)} µm²` : `${Math.round(p.area_px || 0)} px²`}</td>
                            <td style={{ padding: '8px 12px' }}>
                              <span
                                style={{
                                  fontSize: '10px',
                                  fontWeight: 600,
                                  color: p.human_status === 'CONFIRMED' ? '#167D63' : p.human_status === 'REJECTED' ? '#C94B4B' : p.morphology_review_status === 'MORPHOLOGY REVIEW REQUIRED' ? '#D69A36' : '#78827D',
                                }}
                              >
                                {p.human_status === 'CONFIRMED' ? 'Confirmed' : p.human_status === 'REJECTED' ? 'Rejected' : p.morphology_review_status === 'MORPHOLOGY REVIEW REQUIRED' ? 'Review Req' : 'Unreviewed'}
                              </span>
                            </td>
                            <td style={{ padding: '8px 12px', textAlign: 'right' }}>
                              <button
                                onClick={(e) => {
                                  e.stopPropagation();
                                  setSelectedParticleId(p.id);
                                }}
                                style={{
                                  background: isSelected ? '#167D63' : '#FFFFFF',
                                  color: isSelected ? '#FFFFFF' : '#18211F',
                                  border: '1px solid #E5E9E4',
                                  borderRadius: '4px',
                                  padding: '3px 8px',
                                  fontSize: '10px',
                                  fontWeight: 600,
                                  cursor: 'pointer',
                                }}
                              >
                                Inspect
                              </button>
                            </td>
                          </tr>
                        );
                      })}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </section>

"""

full_updated = full_text[:idx_start] + new_workstation_jsx + full_text[idx_end:]

with open("src/components/AiLab.jsx", "w", encoding="utf-8") as f:
    f.write(full_updated)

print("SUCCESS: Workstation JSX completely updated!")
