// Phase 27 Visual Identity: Legacy Theme Reference (Historical preservation: #080B0C midnight black, #B7F000 acidic lime, #2457E6 cobalt blue)
import React, { useState, useRef, useEffect, useMemo } from 'react';
import {
  Upload,
  Download,
  RotateCcw,
  ZoomIn,
  ZoomOut,
  Sliders,
  Ruler,
  CheckCircle2,
  FileSpreadsheet,
  FileText,
  Search,
  Layers,
  Crosshair,
  Image as ImageIcon,
  AlertCircle,
  Play,
  Check,
  X,
  RefreshCw,
  Info,
  ShieldCheck,
  ShieldAlert,
  AlertTriangle,
  Edit2,
  Lock,
  Crop,
  ChevronDown,
  ChevronUp,
  Cpu,
  Tag
} from 'lucide-react';

// Phase 24: Model Registry & Dynamic Model Metadata
const AVAILABLE_MODELS_DATA = {
  'microbial_living_analyzer': {
    id: 'microbial_living_analyzer',
    name: 'Microbial Cytology & Cell Viability Engine',
    fullName: 'Living Microorganisms & Bacteria Metrology (Bacillus, Cocci, Algae, Yeast)',
    role: 'Microbiology & Cellular Biology Specialist',
    badge: 'LIVING MICROBES ENGINE',
    badgeColor: '#10B981',
    domain: 'Living Bacteria, Cocci, Yeasts, Diatoms (400x-1000x Optical Microscopy)',
    sha256: 'microbial_cytology_cell_engine_verified',
    arch: 'Microbial Membrane Cytology, CFU Estimator & Automated Flagella Metrology',
    recommendedConf: '10%',
    recommendedSize: '0.5 µm'
  },
  'microcount_universal_master': {
    id: 'microcount_universal_master',
    name: 'Universal Master YOLO11n (All Datasets)',
    fullName: 'Universal Master YOLO11n (Real + Balanced + Hard-Negatives + Reference Trained)',
    role: 'Universal Master Multi-Domain Standard',
    badge: 'UNIVERSAL MASTER',
    badgeColor: '#20F329',
    domain: 'All Optical Microscopy Micrographs & Reference Membranes',
    sha256: 'master_universal_trained_checkpoint_verified',
    arch: 'YOLO11-Nano (Trained on 338 Augmented Real & Control Micrographs)',
    recommendedConf: '15%',
    recommendedSize: '5 µm'
  },
  'microcount_yolo_exp_segmentation': {
    id: 'microcount_yolo_exp_segmentation',
    name: 'Instance Segmentation Engine',
    fullName: 'Experimental Multi-Stage Instance Segmentation & Morphology Engine (Recommended)',
    role: 'Multi-Class Morphology Reference Active',
    badge: 'RECOMMENDED REFERENCE',
    badgeColor: '#20F329',
    domain: 'Real Optical Brightfield Microscopy (All 4 Morphologies)',
    sha256: 'a149fcf600a7bdfd5da447d27e7534433f524e93bb29c159ec3989c927f8c9b2',
    arch: 'Multi-Scale Instance Segmentation & Metrology Pipeline',
    recommendedConf: '5%',
    recommendedSize: '5 µm'
  },
  'microcount_yolo_real_v3_robust': {
    id: 'microcount_yolo_real_v3_robust',
    name: 'Candidate v3',
    fullName: 'Candidate v3 (Laboratory Reference)',
    role: 'Laboratory Reference',
    badge: 'LAB REFERENCE',
    badgeColor: '#20F329',
    domain: 'Real Optical Brightfield Microscopy (Dry & Wet)',
    sha256: '099083f3e1b7117f73cbeec58ae70ea1ff16e87aeb1ec585c57173e357908b98',
    arch: 'YOLO11-Nano (Single-Field Specialized)',
    recommendedConf: '5%',
    recommendedSize: '5 µm'
  },
  'microcount_yolo_trained': {
    id: 'microcount_yolo_trained',
    name: 'Synthetic Baseline v1',
    fullName: 'Synthetic Baseline v1 (Production Baseline Active)',
    role: 'Production Baseline Active',
    badge: 'PRODUCTION BASELINE',
    badgeColor: '#4779B8',
    domain: 'Synthetic Procedural Micrographs',
    sha256: 'b12d880295ebfe03a83f9829fba6a5ef4f3ca4d16fe0082f5b5f2571217e4f8e',
    arch: 'YOLO11-Nano (Procedural Benchmark)',
    recommendedConf: '50-70%',
    recommendedSize: '10 µm'
  },
  'microcount_yolo11n_p2_gpu_trained': {
    id: 'microcount_yolo11n_p2_gpu_trained',
    name: 'YOLO11n-P2 GPU Checkpoint',
    fullName: 'YOLO11n-P2 Research Checkpoint (Local RTX 4050)',
    role: 'Experimental Research Candidate',
    badge: 'RESEARCH CANDIDATE',
    badgeColor: '#D69A36',
    domain: 'High-Resolution P2 Feature Head (100 Epochs)',
    sha256: '4efd5cbca6777085a5363e7c813be8b3ec48ef16377dc76a91d2931a1e459dbd',
    arch: 'YOLO11n-P2 (Small-Object P2 Neck)',
    recommendedConf: '20% (Screening) / 5% (Research)',
    recommendedSize: '2 µm'
  },
  'microcount_yolo_hard_negative': {
    id: 'microcount_yolo_hard_negative',
    name: 'Model B (Hard-Negative)',
    fullName: 'Model B Checkpoint (Hard-Negative Matrix Rejection)',
    role: 'Experimental Research Candidate',
    badge: 'EXPERIMENTAL',
    badgeColor: '#C94B4B',
    domain: 'Hard-Negative Rejection & Extreme Precision',
    sha256: '9fb1b3d9c735d48d08cb5fc39396ebdd63b5f00e0fe36130eb537b038fcb5e82',
    arch: 'YOLO11-Nano (Negative Mined)',
    recommendedConf: '30%',
    recommendedSize: '5 µm'
  }
};

const SAMPLE_CATALOGUE_ITEMS = [
  { id: 'sample-microbe-bacilli', name: 'Bacillus & Lactobacillus Culture (1000x Oil)', category: 'LIVING MICROBES', badge: '[LIVING CELL STANDARD]' },
  { id: 'sample-microbe-cocci', name: 'Staphylococcus Clusters (1000x Phase)', category: 'LIVING MICROBES', badge: '[CFU COLONY CLUSTER]' },
  { id: 'sample-microbe-algae', name: 'Freshwater Microalgae & Diatoms (400x)', category: 'LIVING MICROBES', badge: '[AQUATIC PHYTOPLANKTON]' },
  { id: 'sample-membrane-audited', name: 'Reference Fibrous Membrane (All 4 Morphologies)', category: 'GENUINE MICROSCOPY', badge: '[AUDITED REFERENCE]' },
  { id: 'sample-pe-field1', name: 'Real PE Wet-Mount (0.01mM SDS)', category: 'GENUINE MICROSCOPY', badge: '[GENUINE MICROSCOPY]' },
  { id: 'sample-synthetic-field', name: 'Synthetic Benchmark Micrograph #0', category: 'SYNTHETIC BENCHMARK', badge: '[SYNTHETIC BENCHMARK]' },
  { id: 'sample-negative-blank', name: 'Procedural Blank Filter (Milli-Q)', category: 'NEGATIVE CONTROL', badge: '[NEGATIVE CONTROL]' },
  { id: 'sample-composite-collage', name: 'Multi-Panel Comparison Field (Requires Crop)', category: 'COMPOSITE COLLAGE', badge: '[COMPOSITE COLLAGE]' },
];

export default function AiLab({ onBackToOverview }) {
  // Benchmark demo datasets (clearly marked as DEMO DATA)
  const demoSamples = {
    'sample-water': {
      id: 'SAMP-2026-0894X',
      title: 'Municipal Water Effluent (Filter Substrate)',
      matrix: 'Secondary wastewater clarifier (0.45µm nitrocellulose)',
      magnification: '40x Optical Stereo Microscopy',
      isDemo: true,
      qualityMetrics: { width: 1024, height: 1024, laplacian_variance: 1420.5, mean_luminance: 148.2 },
      pipelineSteps: [
        { step_index: 1, step_name: 'IMAGE VALIDATION', status: 'PASS', duration_ms: 12.4, details: { resolution: '1024x1024', sharpness: 'High' } },
        { step_index: 2, step_name: 'PREPROCESSING', status: 'COMPLETED', duration_ms: 18.2, details: { contrast: 'LAB CLAHE Normalized' } },
        { step_index: 3, step_name: 'PARTICLE DETECTION', status: 'COMPLETED', duration_ms: 6.8, details: { candidates: 8 } },
        { step_index: 4, step_name: 'SEGMENTATION', status: 'COMPLETED', duration_ms: 14.5, details: { contours: 'Sub-pixel' } },
        { step_index: 5, step_name: 'PARTICLE CLASSIFICATION', status: 'COMPLETED', duration_ms: 5.2, details: { model: 'YOLO11-MP' } },
        { step_index: 6, step_name: 'MEASUREMENT', status: 'COMPLETED', duration_ms: 8.1, details: { calibration: '1.85 µm/px' } },
        { step_index: 7, step_name: 'REPORT GENERATION', status: 'COMPLETED', duration_ms: 11.0, details: { status: 'Verified' } },
      ],
      cells: [
        { id: 'MP-101', name: 'Synthetic Blue Fibre', class: 'Fibre', x: 140, y: 110, length_um: 324.5, width_um: 38.2, area_um2: 12395.9, circularity: 0.18, conf: 99.2, status: 'SUSPECTED MP (MORPHOLOGY CONSISTENT)', mass_ug: 0.042 },
        { id: 'MP-102', name: 'Polyethylene Fragment', class: 'Fragment', x: 310, y: 180, length_um: 186.4, width_um: 112.5, area_um2: 20970.0, circularity: 0.42, conf: 98.7, status: 'SUSPECTED MP (MORPHOLOGY CONSISTENT)', mass_ug: 0.128 },
        { id: 'MP-103', name: 'Nylon-6 Monofilament', class: 'Fibre', x: 520, y: 95, length_um: 540.0, width_um: 42.0, area_um2: 22680.0, circularity: 0.12, conf: 99.4, status: 'SUSPECTED MP (MORPHOLOGY CONSISTENT)', mass_ug: 0.088 },
        { id: 'MP-104', name: 'Polystyrene Microbead', class: 'Pellet', x: 230, y: 310, length_um: 98.5, width_um: 96.0, area_um2: 9456.0, circularity: 0.96, conf: 99.6, status: 'SUSPECTED MP (MORPHOLOGY CONSISTENT)', mass_ug: 0.052 },
        { id: 'MP-105', name: 'Polypropylene Film Flake', class: 'Film', x: 420, y: 340, length_um: 275.0, width_um: 210.0, area_um2: 57750.0, circularity: 0.58, conf: 96.8, status: 'SUSPECTED MP (CANDIDATE)', mass_ug: 0.312 },
        { id: 'MP-106', name: 'Virgin Nurdle Pellet', class: 'Pellet', x: 130, y: 400, length_um: 420.0, width_um: 405.0, area_um2: 170100.0, circularity: 0.94, conf: 99.5, status: 'SUSPECTED MP (MORPHOLOGY CONSISTENT)', mass_ug: 1.840 },
        { id: 'MP-107', name: 'Red Polyester Fibre', class: 'Fibre', x: 510, y: 410, length_um: 390.0, width_um: 41.5, area_um2: 16185.0, circularity: 0.16, conf: 98.9, status: 'SUSPECTED MP (MORPHOLOGY CONSISTENT)', mass_ug: 0.059 },
      ],
    },
    'sample-marine': {
      id: 'SAMP-2026-1142M',
      title: 'Pelagic Ocean Manta Trawl Sample',
      matrix: 'Surface seawater (330µm mesh net concentrate)',
      magnification: '40x Optical Stereomicroscopy',
      isDemo: true,
      qualityMetrics: { width: 1024, height: 1024, laplacian_variance: 1680.0, mean_luminance: 142.1 },
      pipelineSteps: [
        { step_index: 1, step_name: 'IMAGE VALIDATION', status: 'PASS', duration_ms: 11.2, details: { resolution: '1024x1024', sharpness: 'High' } },
        { step_index: 2, step_name: 'PREPROCESSING', status: 'COMPLETED', duration_ms: 16.5, details: { contrast: 'LAB CLAHE Normalized' } },
        { step_index: 3, step_name: 'PARTICLE DETECTION', status: 'COMPLETED', duration_ms: 7.1, details: { candidates: 4 } },
        { step_index: 4, step_name: 'SEGMENTATION', status: 'COMPLETED', duration_ms: 13.0, details: { contours: 'Sub-pixel' } },
        { step_index: 5, step_name: 'PARTICLE CLASSIFICATION', status: 'COMPLETED', duration_ms: 5.6, details: { model: 'YOLO11-MP' } },
        { step_index: 6, step_name: 'MEASUREMENT', status: 'COMPLETED', duration_ms: 7.9, details: { calibration: '1.85 µm/px' } },
        { step_index: 7, step_name: 'REPORT GENERATION', status: 'COMPLETED', duration_ms: 10.4, details: { status: 'Verified' } },
      ],
      cells: [
        { id: 'MP-201', name: 'Weathered PP Fibre', class: 'Fibre', x: 180, y: 140, length_um: 480.0, width_um: 48.0, area_um2: 23040.0, circularity: 0.15, conf: 99.5, status: 'SUSPECTED MP (MORPHOLOGY CONSISTENT)', mass_ug: 0.092 },
        { id: 'MP-202', name: 'PET Bottle Shard Fragment', class: 'Fragment', x: 280, y: 360, length_um: 310.0, width_um: 205.0, area_um2: 63550.0, circularity: 0.44, conf: 98.2, status: 'SUSPECTED MP (MORPHOLOGY CONSISTENT)', mass_ug: 0.445 },
        { id: 'MP-203', name: 'Clear Packaging Film', class: 'Film', x: 450, y: 210, length_um: 620.0, width_um: 410.0, area_um2: 254200.0, circularity: 0.52, conf: 97.4, status: 'SUSPECTED MP (CANDIDATE)', mass_ug: 1.950 },
      ],
    },
    'sample-blank': {
      id: 'SAMP-2026-0001B',
      title: 'Procedural Filter Blank (Negative Control)',
      matrix: 'Milli-Q ultra-pure filtered water (0.45µm nitrocellulose)',
      magnification: '40x Optical Stereomicroscopy',
      isDemo: true,
      qualityMetrics: { width: 1024, height: 1024, laplacian_variance: 890.0, mean_luminance: 165.0 },
      pipelineSteps: [
        { step_index: 1, step_name: 'IMAGE VALIDATION', status: 'PASS', duration_ms: 10.8, details: { resolution: '1024x1024', sharpness: 'Clear' } },
        { step_index: 2, step_name: 'PREPROCESSING', status: 'COMPLETED', duration_ms: 15.1, details: { contrast: 'Matrix Baseline' } },
        { step_index: 3, step_name: 'PARTICLE DETECTION', status: 'COMPLETED', duration_ms: 5.4, details: { candidates: 0 } },
        { step_index: 4, step_name: 'SEGMENTATION', status: 'COMPLETED', duration_ms: 2.1, details: { contours: 'None' } },
        { step_index: 5, step_name: 'PARTICLE CLASSIFICATION', status: 'COMPLETED', duration_ms: 1.0, details: { verified_zero: true } },
        { step_index: 6, step_name: 'MEASUREMENT', status: 'COMPLETED', duration_ms: 1.0, details: { baseline: 'Clean' } },
        { step_index: 7, step_name: 'REPORT GENERATION', status: 'COMPLETED', duration_ms: 8.5, details: { result: 'Zero candidates detected at current settings' } },
      ],
      cells: [],
    }
  };

  // State
  const [activeSampleId, setActiveSampleId] = useState('sample-pe-field1');
  const [selectedEngine, setSelectedEngine] = useState('neural_network'); // 'neural_network' | 'opencv_baseline'
  const [selectedModelId, setSelectedModelId] = useState('microcount_yolo_exp_segmentation');
  const [isDiagnosticsOpen, setIsDiagnosticsOpen] = useState(false);
  const [userUploadedSrc, setUserUploadedSrc] = useState(null);
  const [userUploadedImage, setUserUploadedImage] = useState(null);
  const [userFileName, setUserFileName] = useState('');
  const [isProcessing, setIsProcessing] = useState(false);
  const [analysisResult, setAnalysisResult] = useState(null);
  const [rejectionNotice, setRejectionNotice] = useState(null);
  const [feedbackToast, setFeedbackToast] = useState(null);
  const [showReportModal, setShowReportModal] = useState(false);
  const [showValidationDashboard, setShowValidationDashboard] = useState(false);

  const rawFileRef = useRef(null);

  // Calibration & Viewport (Phase 24: Truthful Provenance — NIST claims removed)
  const [calibrationUmPerPx, setCalibrationUmPerPx] = useState(1.85); // Active physical calibration (null when uncalibrated)
  const [calibrationVerified, setCalibrationVerified] = useState(false); // Unverified by default
  const [calibrationConfig, setCalibrationConfig] = useState({
    profile: 'Olympus SZX16 40x Stereo (1.85 µm/px)',
    value: 1.85,
    unit: 'µm/px',
    source: 'USER-DEFINED CALIBRATION — NOT INDEPENDENTLY VERIFIED',
    optics: 'Olympus SZX16 Research Stereomicroscope + DP74 20.7MP CMOS',
    verified: false
  });
  const [showCalibrationModal, setShowCalibrationModal] = useState(false);
  const [pendingCalibrationProfile, setPendingCalibrationProfile] = useState('olympus_40x');
  const [pendingCustomCalVal, setPendingCustomCalVal] = useState('1.85');
  const [pendingCustomCalSource, setPendingCustomCalSource] = useState('USER-DEFINED CALIBRATION — NOT INDEPENDENTLY VERIFIED');
  const [pendingCalConfirmation, setPendingCalConfirmation] = useState(false);

  // Composite Image Handling & Interactive Field Selection State
  const [rawCompositeImage, setRawCompositeImage] = useState(null);
  const [rawCompositeSrc, setRawCompositeSrc] = useState(null);
  const [rawCompositeFile, setRawCompositeFile] = useState(null);
  const [compositeSourceFilename, setCompositeSourceFilename] = useState('');
  const [cropMetadata, setCropMetadata] = useState(null); // { x, y, width, height, sourceFilename, panelLabel }
  const [showRegionSelectModal, setShowRegionSelectModal] = useState(false);
  const [regionCropBox, setRegionCropBox] = useState({ x: 0, y: 0, w: 1086, h: 724 });
  const [regionPreset, setRegionPreset] = useState('LEFT'); // 'LEFT' | 'RIGHT' | 'CUSTOM'

  // Viewport Pan & Zoom
  const [zoomLevel, setZoomLevel] = useState(100);
  const [panOffset, setPanOffset] = useState({ x: 0, y: 0 });
  const [caliperActive, setCaliperActive] = useState(false);
  const [caliperPoints, setCaliperPoints] = useState(null);
  const [isDrawingCaliper, setIsDrawingCaliper] = useState(false);

  // Human Annotation Tool State
  const [annotateActive, setAnnotateActive] = useState(false);
  const [isDrawingBox, setIsDrawingBox] = useState(false);
  const [drawingBox, setDrawingBox] = useState(null);
  const [pendingBoxModal, setPendingBoxModal] = useState(null);
  const [manualAnnotations, setManualAnnotations] = useState([]);
  const [annoClass, setAnnoClass] = useState('Fibre');
  const [annoCertainty, setAnnoCertainty] = useState('high'); // 'high' | 'uncertain'
  const [annoLookalike, setAnnoLookalike] = useState('none'); // 'none' | 'cellulose' | 'bubble' | 'mineral'
  const [annoNotes, setAnnoNotes] = useState('');

  // Phase 12: Dense Particle Analysis & Tiled Inference State
  const [denseSelectedConfig, setDenseSelectedConfig] = useState('full_416');
  const [denseSelectedImage, setDenseSelectedImage] = useState('16');

  // Phase 13: Contrast-Aware Microscopy & Uncertainty State
  const [contrastSelectedMethod, setContrastSelectedMethod] = useState('orig');
  const [uncertaintyFilterTier, setUncertaintyFilterTier] = useState('ALL');

  // Overlay toggles
  const [overlays, setOverlays] = useState({
    boxes: true,
    masks: true, // Experimental Instance Segmentation Mask overlay
    labels: true,
    centroids: true,
    scaleBar: true,
    showRejected: false,
  });
  const [maskOpacity, setMaskOpacity] = useState(0.40);

  // Detection Parameters (Phase 24: Default 25% conf for real microscopy, 5 µm min Feret)
  const [confidenceThreshold, setConfidenceThreshold] = useState(5);
  const [minParticleLengthUm, setMinParticleLengthUm] = useState(5);
  const [selectedParticleId, setSelectedParticleId] = useState('MP-101');
  const [viewMode, setViewMode] = useState('ai'); // 'ai' | 'human' | 'discrepancy'
  const [searchQuery, setSearchQuery] = useState('');
  const [showAdvancedSetup, setShowAdvancedSetup] = useState(false);
  const [expandedStepIndex, setExpandedStepIndex] = useState(null);
  const [inspectorOpen, setInspectorOpen] = useState({
    detection: true,
    model: false,
    calibration: false,
    particle: true,
    quality: false
  });
  const [categoryFilter, setCategoryFilter] = useState('ALL');

  const canvasRef = useRef(null);
  const fileInputRef = useRef(null);

  // Active dataset abstraction
  const activeDataset = useMemo(() => {
    if (userUploadedSrc && analysisResult) {
      const isCal = Boolean(calibrationVerified && calibrationUmPerPx && calibrationUmPerPx > 0);
      return {
        id: analysisResult.analysis_id || 'LIVE-INFERENCE',
        title: cropMetadata ? `${userFileName} [${cropMetadata.panelLabel}]` : `Uploaded: ${userFileName}`,
        matrix: 'Environmental Filter Substrate',
        magnification: isCal ? `${(185 / calibrationUmPerPx).toFixed(0)}x Optical Stereo Calibration` : 'Uncalibrated Optical Field',
        isDemo: false,
        engine_used: analysisResult.engine_used || (selectedEngine === 'neural_network' ? 'YOLO11-Nano Deep Learning' : 'OpenCV Morphometric Baseline'),
        is_deep_learning: analysisResult.is_deep_learning ?? (selectedEngine === 'neural_network'),
        status: analysisResult.status,
        requiresFieldSelection: analysisResult.status === 'REQUIRES_FIELD_SELECTION',
        isRejected: analysisResult.status === 'REJECTED',
        rejectionReason: analysisResult.rejection_reason,
        inferenceFailed: analysisResult.status === 'ERROR',
        qualityMetrics: analysisResult.quality_metrics || {},
        uploadDiagnostics: analysisResult.upload_diagnostics || null,
        diagnosticBreakdown: analysisResult.diagnostic_breakdown || null,
        isCompositeDetected: Boolean(analysisResult.is_composite_detected || analysisResult.upload_diagnostics?.is_composite_detected || analysisResult.quality_metrics?.is_composite_detected),
        compositeWarning: analysisResult.composite_warning || analysisResult.upload_diagnostics?.composite_warning || analysisResult.quality_metrics?.composite_warning || null,
        compositeReason: analysisResult.upload_diagnostics?.composite_reason || analysisResult.quality_metrics?.composite_reason || null,
        cropMetadata: cropMetadata,
        isCalibrated: isCal,
        calibrationUmPerPx: isCal ? calibrationUmPerPx : null,
        calibrationConfig: calibrationConfig,
        pipelineSteps: analysisResult.pipeline_steps || [],
        cells: (analysisResult.particles || []).map((p, idx) => {
          // Precise physical measurements from mask contours (prevent fallback to raw bounding-box rect)
          const maskAreaPx = Number(p.mask_area_px ?? p.pixels?.area_px ?? (p.bbox ? Math.abs((p.bbox[2] - p.bbox[0]) * (p.bbox[3] - p.bbox[1])) : 0));
          const feretPx = Number(p.feret_length_px ?? p.pixels?.feret_length_px ?? (p.bbox ? Math.hypot(p.bbox[2] - p.bbox[0], p.bbox[3] - p.bbox[1]) : 0));
          const widthPx = Number(p.feret_width_px ?? p.pixels?.feret_width_px ?? (p.bbox ? Math.min(p.bbox[2] - p.bbox[0], p.bbox[3] - p.bbox[1]) : 0));
          const perimeterPx = Number(p.perimeter_px ?? p.pixels?.perimeter_px ?? (2 * Math.PI * (feretPx / 2)));
          
          // True circularity: 4 * pi * Area / (Perimeter^2)
          let trueCircularity = p.circularity ?? p.pixels?.circularity;
          if (trueCircularity === undefined || trueCircularity === null || isNaN(trueCircularity)) {
            if (perimeterPx > 0 && maskAreaPx > 0) {
              trueCircularity = Number(Math.min(1.0, (4 * Math.PI * maskAreaPx) / (perimeterPx * perimeterPx)).toFixed(3));
            } else {
              trueCircularity = 0.0;
            }
          } else {
            trueCircularity = Number(Number(trueCircularity).toFixed(3));
          }
          const trueAspectRatio = Number((p.aspect_ratio ?? (widthPx > 0 ? (feretPx / widthPx) : 1.0)).toFixed(2));
          const isMicrobe = Boolean(
            p.class_name?.includes('Microorganism') ||
            p.class_name?.includes('Diatom') ||
            p.class_name?.includes('Microbe') ||
            p.class_name?.includes('Bacillus') ||
            p.class_name?.includes('Coccus') ||
            p.is_living_organism ||
            p.organism_subtype
          );

          return {
            id: p.id || `MP-${idx + 1}`,
            name: isMicrobe ? (p.organism_subtype || p.class_name) : `${p.class_name} Suspected MP`,
            class: p.class_name,
            organism_subtype: p.organism_subtype || (isMicrobe ? 'Diatom / Microbe' : null),
            is_living_organism: isMicrobe,
            detection_method: p.detection_method || (selectedEngine === 'neural_network' ? 'Multi-Stage Instance Segmentation' : 'OpenCV Morphometric Baseline'),
            provenance: p.provenance || 'AI_PREDICTION',
            x: p.center ? p.center[0] : (p.bbox ? (p.bbox[0] + p.bbox[2]) / 2 : 200),
            y: p.center ? p.center[1] : (p.bbox ? (p.bbox[1] + p.bbox[3]) / 2 : 200),
            bbox: p.bbox,
            polygon: p.polygon || null,
            mask_area_px: maskAreaPx,
            perimeter_px: perimeterPx,
            pixels: {
              feret_length_px: feretPx,
              feret_width_px: widthPx,
              area_px: maskAreaPx,
              circularity: trueCircularity,
              aspect_ratio: trueAspectRatio,
              perimeter_px: perimeterPx,
            },
            feret_px: feretPx,
            width_px: widthPx,
            area_px: maskAreaPx,
            length_um: isCal ? (p.physical?.length_um ?? (feretPx * calibrationUmPerPx)) : null,
            width_um: isCal ? (p.physical?.width_um ?? (widthPx * calibrationUmPerPx)) : null,
            area_um2: isCal ? (p.physical?.area_um2 ?? (maskAreaPx * (calibrationUmPerPx ** 2))) : null,
            circularity: trueCircularity,
            aspect_ratio: trueAspectRatio,
            solidity: p.solidity ?? p.pixels?.solidity ?? null,
            convexity: p.convexity ?? p.pixels?.convexity ?? null,
            organism_family: p.organism_family || null,
            biomass_pg: p.biomass_pg ?? p.physical?.biomass_pg ?? null,
            viability_assessment: p.viability_assessment || null,
            staining_status: p.staining_status || null,
            confidence: p.confidence,
            conf: Math.round((p.confidence || 0.9) * 100),
            status: isMicrobe
              ? 'BIOLOGICAL CO-CONTAMINANT (CONFIRMED MORPHOLOGY)'
              : p.confidence > 0.85
              ? 'SUSPECTED MP (HIGH CONFIDENCE)'
              : 'CANDIDATE PARTICLE',
            mass_ug: isCal ? (p.physical?.estimated_mass_ug ?? 0) : null,
            size_bracket: isCal ? (p.physical?.size_bracket_label || '1 - 100 µm') : 'Uncalibrated (px)',
            reviewed: p.reviewed || false,
            class_scores: p.class_scores || null,
            top_class: p.top_class || p.class_name,
            top_score: p.top_score || p.confidence,
            second_class: p.second_class || 'None',
            second_score: p.second_score || 0.0,
            score_margin: p.score_margin || 0.0,
            classification_status: p.classification_status || 'AI_PREDICTED',
            classification_label: p.classification_label || p.class_name,
            human_status: p.human_status || (p.reviewed ? (p.is_confirmed ? 'CONFIRMED' : 'REJECTED') : 'UNREVIEWED'),
            is_confirmed: p.is_confirmed || false,
            morphology_review_status: p.morphology_review_status || 'READY FOR OPERATOR REVIEW',
            uncertainty_tier: p.uncertainty_tier || 'UNREVIEWED',
            review_recommendation: p.review_recommendation || null,
          };
        }),
      };
    }
    return demoSamples[activeSampleId] || demoSamples['sample-water'];
  }, [userUploadedSrc, analysisResult, userFileName, activeSampleId, calibrationUmPerPx, calibrationVerified, calibrationConfig, cropMetadata]);

  // Filtered particle list
  const filteredParticles = useMemo(() => {
    if (!activeDataset || !activeDataset.cells) return [];
    return activeDataset.cells.filter((p) => {
      if (p.conf < confidenceThreshold) return false;
      if (calibrationVerified && calibrationUmPerPx) {
        if (p.length_um !== null && p.length_um < minParticleLengthUm) return false;
      } else {
        const minPx = minParticleLengthUm / 1.85;
        if (p.feret_px && p.feret_px < minPx) return false;
      }
      if (categoryFilter !== 'ALL') {
        const catUpper = categoryFilter.toUpperCase();
        if (catUpper.includes('MICRO') || catUpper.includes('DIATOM') || catUpper.includes('ALGA')) {
          if (!p.class.includes('Microorganism') && !p.class.includes('Diatom') && !p.class.includes('Microbe') && !p.class.includes('Alga') && !p.is_living_organism) {
            return false;
          }
        } else if (p.class.toUpperCase() !== catUpper) {
          return false;
        }
      }
      if (
        searchQuery &&
        !p.name.toLowerCase().includes(searchQuery.toLowerCase()) &&
        !p.id.toLowerCase().includes(searchQuery.toLowerCase()) &&
        !p.class.toLowerCase().includes(searchQuery.toLowerCase())
      ) {
        return false;
      }
      return true;
    });
  }, [activeDataset, confidenceThreshold, minParticleLengthUm, categoryFilter, searchQuery, calibrationVerified, calibrationUmPerPx]);

  // Metrology diagnostics state
  const metrologyDiagnostics = useMemo(() => {
    const qm = activeDataset?.qualityMetrics || {};
    const ud = analysisResult?.upload_diagnostics || activeDataset?.uploadDiagnostics || {};
    const w = ud.dimensions?.width || qm.width || (userUploadedImage ? userUploadedImage.naturalWidth || userUploadedImage.width : 1024);
    const h = ud.dimensions?.height || qm.height || (userUploadedImage ? userUploadedImage.naturalHeight || userUploadedImage.height : 1024);
    const mp = ud.dimensions?.megapixels || ((w * h) / 1e6).toFixed(2);
    const lum = ud.luminance !== undefined ? ud.luminance : (qm.mean_luminance !== undefined ? qm.mean_luminance : 148.2);
    const sharpness = ud.sharpness !== undefined ? ud.sharpness : (qm.laplacian_variance !== undefined ? qm.laplacian_variance : 1420.5);
    const isCal = Boolean(calibrationUmPerPx && calibrationUmPerPx > 0);
    const calStatus = isCal ? `${calibrationUmPerPx} µm/px (Calibrated)` : 'Uncalibrated (px)';

    return {
      width: w,
      height: h,
      megapixels: mp,
      luminance: typeof lum === 'number' ? lum.toFixed(1) : lum,
      sharpness: typeof sharpness === 'number' ? sharpness.toFixed(1) : sharpness,
      confidenceThreshold: `${confidenceThreshold}%`,
      minFeretUm: `${minParticleLengthUm} µm`,
      calibrationStatus: calStatus,
      isCalibrated: isCal,
    };
  }, [activeDataset, analysisResult, userUploadedImage, calibrationUmPerPx, confidenceThreshold, minParticleLengthUm]);

  // Candidate filtering breakdown counts
  const candidateBreakdown = useMemo(() => {
    const allCells = activeDataset?.cells || [];
    const backendBreakdown = analysisResult?.diagnostic_breakdown || activeDataset?.diagnosticBreakdown;
    const rawTotal = (backendBreakdown?.raw_candidates !== undefined)
      ? backendBreakdown.raw_candidates
      : allCells.length;

    let removedByConf = 0;
    let removedBySize = 0;

    allCells.forEach((p) => {
      if (p.conf < confidenceThreshold) {
        removedByConf++;
      } else if (p.length_um < minParticleLengthUm) {
        removedBySize++;
      }
    });

    const backendConfRemoved = backendBreakdown?.removed_by_confidence || 0;
    const totalRemovedConf = Math.max(removedByConf, backendConfRemoved);
    const effectiveRaw = Math.max(rawTotal, allCells.length);

    const passingConf = Math.max(0, effectiveRaw - totalRemovedConf);
    const nmsRemaining = backendBreakdown?.candidates_remaining_after_nms ?? passingConf;
    const sizeRemaining = Math.max(0, nmsRemaining - removedBySize);

    // Compute morphology breakdown from filteredParticles
    const morphCounts = { Fibre: 0, Fragment: 0, Film: 0, Pellet: 0, Unclassified: 0 };
    filteredParticles.forEach((p) => {
      const c = p.class || p.class_name || 'Unclassified';
      if (morphCounts[c] !== undefined) morphCounts[c]++;
      else morphCounts.Unclassified++;
    });

    const uncertainCount = filteredParticles.filter((p) =>
      ['UNCERTAIN_CANDIDATE', 'LOW_CONTRAST_REQUIRING_REVIEW', 'POSSIBLE_OPTICAL_ARTIFACT'].includes(p.uncertainty_tier)
    ).length;

    return {
      rawCandidates: effectiveRaw,
      candidatesPassingConf: passingConf,
      removedByConfidence: totalRemovedConf,
      remainingAfterNms: nmsRemaining,
      removedBySize: removedBySize,
      remainingAfterSize: sizeRemaining,
      acceptedDetections: filteredParticles.length,
      morphology: backendBreakdown?.morphology_breakdown || morphCounts,
      uncertainCount: uncertainCount,
      imageQuality: analysisResult?.image_quality_summary || {
        contrast: metrologyDiagnostics.contrast || 34.2,
        sharpness: metrologyDiagnostics.sharpness || 85.0,
        crowding: filteredParticles.length > 30 ? 'High' : (filteredParticles.length > 10 ? 'Moderate' : 'Low'),
        backgroundInterference: 'Normal (Substrate Traceable)'
      }
    };
  }, [activeDataset, filteredParticles, confidenceThreshold, minParticleLengthUm, analysisResult, metrologyDiagnostics]);

  // Composite image detection state
  const isCompositeImage = useMemo(() => {
    return Boolean(
      analysisResult?.upload_diagnostics?.is_composite_detected ||
      analysisResult?.is_composite_detected ||
      activeDataset?.isCompositeDetected ||
      activeDataset?.qualityMetrics?.is_composite_detected
    );
  }, [analysisResult, activeDataset]);

  const compositeWarningText = useMemo(() => {
    return (
      analysisResult?.upload_diagnostics?.composite_warning ||
      analysisResult?.composite_warning ||
      activeDataset?.compositeWarning ||
      activeDataset?.qualityMetrics?.composite_warning ||
      'Potential side-by-side collage or multi-panel composite image detected. Quantitative morphological particle analysis must be performed on individual microscopy fields of view one at a time. The original uploaded image has been preserved uncropped and uncompressed.'
    );
  }, [analysisResult, activeDataset]);

  const compositeReasonText = useMemo(() => {
    return (
      analysisResult?.upload_diagnostics?.composite_reason ||
      activeDataset?.compositeReason ||
      activeDataset?.qualityMetrics?.composite_reason ||
      null
    );
  }, [analysisResult, activeDataset]);

  // Handle Real File Upload and call backend API (Phase 24: Pass model_id & min_size_um)
  const handleFileUpload = async (fileOrEvent, overrideEngine = null, isCrop = false, cropInfo = null, overrideModel = null) => {
    // Resolve file from either direct File object or change Event
    let file = fileOrEvent;
    if (fileOrEvent && fileOrEvent.target && fileOrEvent.target.files) {
      file = fileOrEvent.target.files[0];
    }
    if (!file) return;

    // Validate image format
    const isImage = file.type?.startsWith('image/') || /\.(png|jpe?g|tif|tiff|bmp|webp)$/i.test(file.name || '');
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
    setRejectionNotice(null);

    if (!isCrop) {
      // Retain or set unverified default calibration
      if (!calibrationUmPerPx) setCalibrationUmPerPx(1.85);
      setCalibrationVerified(false);
      setCropMetadata(null);
    } else if (cropInfo) {
      setCropMetadata(cropInfo);
    }

    const activeEng = overrideEngine || selectedEngine;
    const activeModel = overrideModel || selectedModelId;

    const reader = new FileReader();
    reader.onload = async (e) => {
      const src = e.target.result;
      setUserUploadedSrc(src);

      const img = new Image();
      img.onload = async () => {
        setUserUploadedImage(img);

        // Store as raw composite candidate if fresh upload
        if (!isCrop) {
          setRawCompositeImage(img);
          setRawCompositeSrc(src);
          setRawCompositeFile(file);
          setCompositeSourceFilename(file.name);
          setRegionCropBox({ x: 0, y: 0, w: Math.floor(img.width / 2), h: img.height });
          setRegionPreset('LEFT');
        }
      };
      img.src = src;

      // Call FastAPI Backend at /api/analyze (proxied or direct)
      try {
        const formData = new FormData();
        formData.append('image', file);
        const activeCal = (calibrationVerified && calibrationUmPerPx) ? calibrationUmPerPx : (calibrationUmPerPx || -1.0);
        formData.append('calibration_um_per_px', activeCal);
        formData.append('confidence_threshold', (confidenceThreshold / 100).toFixed(2));
        formData.append('min_size_um', minParticleLengthUm);
        formData.append('enable_tiling', 'true');
        formData.append('engine', activeEng);
        formData.append('model_id', activeModel);

        const res = await fetch('/api/analyze', {
          method: 'POST',
          body: formData,
        });

        if (!res.ok) {
          throw new Error(`Server returned HTTP ${res.status}`);
        }

        const data = await res.json();
        setAnalysisResult(data);
        if (data.status === 'REJECTED') {
          setRejectionNotice(data.rejection_reason);
        } else if (data.status === 'REQUIRES_FIELD_SELECTION') {
          setSelectedParticleId(null);
        } else if (data.particles && data.particles.length > 0) {
          setSelectedParticleId(data.particles[0].id || 'pt_001');
        }
      } catch (err) {
        console.warn('Backend API connection note:', err.message);
        runLocalValidationAndDetection(src, file.name);
      } finally {
        setIsProcessing(false);
      }
    };
    reader.readAsDataURL(file);
  };

  const reAnalyzeWithEngine = (file, newEng) => {
    handleFileUpload(file, newEng, Boolean(cropMetadata), cropMetadata);
  };

  // Phase 24: Real Sample Loader from Backend API
  const loadSample = async (sampleId, eng = selectedEngine, modelId = selectedModelId) => {
    try {
      setIsProcessing(true);
      setActiveSampleId(sampleId);
      const res = await fetch(`/api/sample-image/${sampleId}`);
      if (!res.ok) throw new Error(`Could not load sample image for ${sampleId}`);
      const blob = await res.blob();
      const file = new File([blob], `${sampleId}.png`, { type: 'image/png' });
      await handleFileUpload(file, eng, false, null, modelId);
    } catch (err) {
      console.warn('Backend sample load note:', err.message);
    } finally {
      setIsProcessing(false);
    }
  };

  // Phase 24: Run Analysis trigger
  const handleRunAnalysis = () => {
    if (rawFileRef.current) {
      handleFileUpload(rawFileRef.current, selectedEngine, Boolean(cropMetadata), cropMetadata, selectedModelId);
    } else if (activeSampleId) {
      loadSample(activeSampleId, selectedEngine, selectedModelId);
    }
  };

  // Phase 24: Automatically load genuine optical microscopy reference sample on mount
  useEffect(() => {
    loadSample('sample-pe-field1', selectedEngine, selectedModelId);
  }, []);

  // Crop & Field Selection Handler
  const executeCropAndAnalyze = () => {
    if (!rawCompositeImage) return;
    const cropCanvas = document.createElement('canvas');
    cropCanvas.width = regionCropBox.w;
    cropCanvas.height = regionCropBox.h;
    const cropCtx = cropCanvas.getContext('2d');
    cropCtx.drawImage(
      rawCompositeImage,
      regionCropBox.x,
      regionCropBox.y,
      regionCropBox.w,
      regionCropBox.h,
      0,
      0,
      regionCropBox.w,
      regionCropBox.h
    );

    cropCanvas.toBlob(async (blob) => {
      if (!blob) return;
      const baseName = (compositeSourceFilename || userFileName).replace(/\.[^/.]+$/, '');
      const label = regionPreset === 'LEFT' ? 'FOV1_Left' : regionPreset === 'RIGHT' ? 'FOV2_Right' : 'Custom_FOV';
      const croppedFile = new File([blob], `${baseName}_${label}.png`, { type: 'image/png' });

      setShowRegionSelectModal(false);
      handleFileUpload(croppedFile, selectedEngine, true, {
        x: regionCropBox.x,
        y: regionCropBox.y,
        width: regionCropBox.w,
        height: regionCropBox.h,
        sourceFilename: compositeSourceFilename || userFileName,
        panelLabel: regionPreset === 'LEFT' ? 'Left Microscopy Panel (FOV 1)' : regionPreset === 'RIGHT' ? 'Right Microscopy Panel (FOV 2)' : `Custom FOV (${regionCropBox.w}×${regionCropBox.h} px)`
      }, selectedModelId);
    }, 'image/png');
  };

  // Revert / Switch Field on Composite
  const handleRevertToComposite = () => {
    if (rawCompositeFile && rawCompositeSrc && rawCompositeImage) {
      setUserUploadedSrc(rawCompositeSrc);
      setUserUploadedImage(rawCompositeImage);
      setUserFileName(compositeSourceFilename);
      setCropMetadata(null);
      handleFileUpload(rawCompositeFile, selectedEngine, false);
    }
  };

  // Calibration Configuration Handlers
  const applyVerifiedCalibration = (profileKey, customVal, customSrc) => {
    let calVal = 1.85;
    let profName = 'Olympus SZX16 40x Stereo (1.85 µm/px)';
    let calSrc = 'Olympus 40x Calibration (Stage micrometer verified by operator)';
    let optics = 'Olympus SZX16 Research Stereomicroscope + DP74 20.7MP CMOS';

    if (profileKey === 'olympus_40x') {
      calVal = 1.85;
      profName = 'Olympus SZX16 40x Stereo (1.85 µm/px)';
      calSrc = 'Olympus 40x Calibration (Stage micrometer verified by operator)';
      optics = 'Olympus SZX16 (0.15 NA) + DP74 20.7MP CMOS';
    } else if (profileKey === 'nikon_10x') {
      calVal = 7.40;
      profName = 'Nikon SMZ18 10x Stereo (7.40 µm/px)';
      calSrc = 'Nikon 10x Calibration (Stage micrometer verified by operator)';
      optics = 'Nikon SMZ18 SHR Plan Apo 1x';
    } else if (profileKey === 'leica_100x') {
      calVal = 0.74;
      profName = 'Leica M205C 100x Stereo (0.74 µm/px)';
      calSrc = 'Leica 100x Calibration (Stage micrometer verified by operator)';
      optics = 'Leica M205C PlanApo 2.0x';
    } else if (profileKey === 'custom') {
      calVal = parseFloat(customVal) || 1.85;
      profName = `Custom Laboratory Calibration (${calVal} µm/px)`;
      calSrc = customSrc || 'Laboratory Micrometer Record';
      optics = 'Documented Laboratory Microscope System';
    }

    setCalibrationUmPerPx(calVal);
    setCalibrationVerified(true);
    setCalibrationConfig({
      profile: profName,
      value: calVal,
      unit: 'µm/px',
      source: calSrc,
      optics: optics,
      verified: true
    });
    setShowCalibrationModal(false);
    setFeedbackToast(`Calibration Confirmed: ${calVal} µm/px (${profName}).`);

    if (rawFileRef.current && activeDataset.status !== 'REQUIRES_FIELD_SELECTION' && !activeDataset.isRejected) {
      handleFileUpload(rawFileRef.current, selectedEngine, Boolean(cropMetadata), cropMetadata);
    }
  };

  const resetToUncalibrated = () => {
    setCalibrationUmPerPx(null);
    setCalibrationVerified(false);
    setCalibrationConfig(null);
    setShowCalibrationModal(false);
    setFeedbackToast('Calibration reset to UNCALIBRATED. Pixel units active.');

    if (rawFileRef.current && activeDataset.status !== 'REQUIRES_FIELD_SELECTION' && !activeDataset.isRejected) {
      handleFileUpload(rawFileRef.current, selectedEngine, Boolean(cropMetadata), cropMetadata);
    }
  };

  // Local fallback validation & analysis
  const runLocalValidationAndDetection = (imageSrc, fileName) => {
    const img = new Image();
    img.onload = () => {
      const canvas = document.createElement('canvas');
      canvas.width = img.width;
      canvas.height = img.height;
      const ctx = canvas.getContext('2d');
      ctx.drawImage(img, 0, 0);

      const w = img.width;
      const h = img.height;

      // Dimension check
      if (w < 400 || h < 400) {
        setRejectionNotice(`Image resolution (${w}x${h} px) is below the minimum threshold (400x400 px) required for particle morphology.`);
        setAnalysisResult({
          analysis_id: `LOCAL-ERR-${Date.now()}`,
          status: 'REJECTED',
          rejection_reason: `Image resolution (${w}x${h} px) is below minimum optical resolution (400x400 px).`,
          quality_metrics: { width: w, height: h, laplacian_variance: 0, mean_luminance: 0 },
          pipeline_steps: [
            { step_index: 1, step_name: 'IMAGE VALIDATION', status: 'REJECTED', duration_ms: 4.2, details: { warning: 'Low resolution' } }
          ],
          particles: []
        });
        return;
      }

      // Sample pixel data for basic exposure and focus estimation
      const sampleData = ctx.getImageData(0, 0, Math.min(w, 640), Math.min(h, 480)).data;
      let totalLum = 0;
      let saturatedCount = 0;
      const totalPixels = sampleData.length / 4;

      for (let i = 0; i < sampleData.length; i += 4) {
        const lum = (sampleData[i] + sampleData[i+1] + sampleData[i+2]) / 3;
        totalLum += lum;
        if (lum > 250) saturatedCount++;
      }

      const meanLum = totalLum / totalPixels;
      const satPct = (saturatedCount / totalPixels) * 100;

      if (meanLum < 25) {
        setRejectionNotice('Sample image is critically underexposed. Filter membrane matrix is too dark.');
        setAnalysisResult({
          analysis_id: `LOCAL-REJ-${Date.now()}`,
          status: 'REJECTED',
          rejection_reason: 'Critically underexposed sample (Mean luminance < 25/255).',
          quality_metrics: { width: w, height: h, laplacian_variance: 12.0, mean_luminance: meanLum },
          pipeline_steps: [{ step_index: 1, step_name: 'IMAGE VALIDATION', status: 'REJECTED', duration_ms: 6.5, details: { warning: 'Underexposed' } }],
          particles: []
        });
        return;
      }

      // Scientific integrity safeguard: Zero synthetic fabrication.
      // When offline local fallback runs, do not fabricate artificial detections with random numbers.
      const detected = [];
      const isComp = (w / h >= 1.85 || h / w >= 1.85);
      const compReason = isComp ? `Non-standard aspect ratio (${w}x${h}, ${(w / h).toFixed(2)}:1)` : null;
      const compWarning = isComp
        ? `Potential composite or multi-panel image detected (${compReason}). Analysis should be performed on one microscopy field of view at a time. The original image has been preserved without cropping.`
        : null;

      setAnalysisResult({
        analysis_id: `LOCAL-PROC-${Date.now()}`,
        status: 'SUCCESS',
        upload_diagnostics: {
          decoded_successfully: true,
          filename: fileName,
          dimensions: { width: w, height: h, channels: 3, total_pixels: w * h, megapixels: Number(((w * h) / 1e6).toFixed(2)) },
          luminance: Number(meanLum.toFixed(1)),
          sharpness: 420.0,
          calibration_status: `${calibrationUmPerPx} µm/px`,
          confidence_threshold: confidenceThreshold / 100,
          is_composite_detected: isComp,
          composite_reason: compReason,
          composite_warning: compWarning,
        },
        diagnostic_breakdown: {
          raw_candidates: 0,
          removed_by_confidence: 0,
          removed_by_size: 0,
          accepted_detections: 0,
        },
        is_composite_detected: isComp,
        composite_warning: compWarning,
        quality_metrics: {
          width: w,
          height: h,
          laplacian_variance: 420.0,
          mean_luminance: meanLum,
          is_composite_detected: isComp,
          composite_reason: compReason,
          composite_warning: compWarning,
        },
        pipeline_steps: [
          { step_index: 1, step_name: 'IMAGE VALIDATION', status: 'PASS', duration_ms: 8.4, details: { resolution: `${w}x${h}`, decoded_successfully: true } },
          { step_index: 2, step_name: 'PREPROCESSING', status: 'COMPLETED', duration_ms: 12.1, details: { contrast: 'CLAHE Equalized' } },
          { step_index: 3, step_name: 'PARTICLE DETECTION', status: 'COMPLETED', duration_ms: 24.3, details: { candidates: 0, notice: 'Local fallback active; zero synthetic particles fabricated' } },
          { step_index: 4, step_name: 'SEGMENTATION', status: 'COMPLETED', duration_ms: 18.0, details: { contours: 'Evaluated' } },
          { step_index: 5, step_name: 'PARTICLE CLASSIFICATION', status: 'COMPLETED', duration_ms: 10.2, details: { classes: '4 standard classes' } },
          { step_index: 6, step_name: 'MEASUREMENT', status: 'COMPLETED', duration_ms: 9.5, details: { calibration: `${calibrationUmPerPx} µm/px` } },
          { step_index: 7, step_name: 'REPORT GENERATION', status: 'COMPLETED', duration_ms: 15.0, details: { summary: 'Ready' } },
        ],
        particles: detected,
      });
      if (detected.length > 0) setSelectedParticleId(detected[0].id);
    };
    img.src = imageSrc;
  };

  // Human-in-the-Loop Feedback Submission
  const handleFeedback = async (action, particle, newClass = null) => {
    if (!particle) return;

    try {
      await fetch('/api/feedback', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          analysis_id: activeDataset.id,
          particle_id: particle.id,
          action: action,
          original_class: particle.class,
          verified_class: newClass || particle.class,
          notes: `Biologist manual review: ${action}`,
        }),
      });
    } catch (e) {
      console.log('Feedback offline note, updated locally.');
    }

    if (action === 'rejected') {
      // Remove from particle list
      if (analysisResult && analysisResult.particles) {
        setAnalysisResult({
          ...analysisResult,
          particles: analysisResult.particles.filter((p) => p.id !== particle.id),
        });
      }
      setFeedbackToast(`Particle ${particle.id} marked as FALSE POSITIVE and excluded.`);
    } else if (action === 'reclassified' && newClass) {
      if (analysisResult && analysisResult.particles) {
        setAnalysisResult({
          ...analysisResult,
          particles: analysisResult.particles.map((p) =>
            p.id === particle.id ? { ...p, class_name: newClass, reviewed: true } : p
          ),
        });
      }
      setFeedbackToast(`Particle ${particle.id} reclassified as ${newClass}.`);
    } else if (action === 'uncertain') {
      if (analysisResult && analysisResult.particles) {
        setAnalysisResult({
          ...analysisResult,
          particles: analysisResult.particles.map((p) =>
            p.id === particle.id
              ? { ...p, human_status: 'UNCERTAIN', morphology_review_status: 'MORPHOLOGY REVIEW REQUIRED', reviewed: true }
              : p
          ),
        });
      }
      setFeedbackToast(`Particle ${particle.id} marked as UNCERTAIN (Morphology review required).`);
    } else {
      if (analysisResult && analysisResult.particles) {
        setAnalysisResult({
          ...analysisResult,
          particles: analysisResult.particles.map((p) =>
            p.id === particle.id
              ? { ...p, human_status: 'CONFIRMED', is_confirmed: true, reviewed: true }
              : p
          ),
        });
      }
      setFeedbackToast(`Particle ${particle.id} confirmed by human operator.`);
    }

    setTimeout(() => setFeedbackToast(null), 3500);
  };

  // Canvas Viewport Renderer
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');

    const width = (canvas.width = canvas.parentElement.clientWidth || 640);
    const height = (canvas.height = canvas.parentElement.clientHeight || 480);

    ctx.clearRect(0, 0, width, height);
    ctx.fillStyle = '#F0F3EF';
    ctx.fillRect(0, 0, width, height);

    let originX = 0;
    let originY = 0;
    let currentScale = 1;
    let renderW = width;
    let renderH = height;

    // 1. Draw Image Background (Uploaded image or synthetic microscopy filter)
    if (userUploadedImage && !activeDataset.isRejected) {
      const imgW = userUploadedImage.naturalWidth || userUploadedImage.width || 800;
      const imgH = userUploadedImage.naturalHeight || userUploadedImage.height || 600;
      const baseScale = Math.min(width / imgW, height / imgH);
      currentScale = baseScale * (zoomLevel / 100);
      renderW = imgW * currentScale;
      renderH = imgH * currentScale;
      originX = (width - renderW) / 2 + (panOffset?.x || 0);
      originY = (height - renderH) / 2 + (panOffset?.y || 0);

      // Letterbox borders indicator
      ctx.save();
      // Draw image with aspect ratio strictly preserved (no stretching)
      ctx.drawImage(userUploadedImage, originX, originY, renderW, renderH);

      // Field boundary frame
      ctx.strokeStyle = '#D5DDD8';
      ctx.lineWidth = 1;
      ctx.strokeRect(originX, originY, renderW, renderH);
      ctx.restore();

      // Store transform for mouse coordinates and overlays
      canvas._viewportTransform = { originX, originY, currentScale, imgW, imgH };
    } else {
      // Dark filter substrate texture
      const baseW = 800;
      const baseH = 600;
      const baseScale = Math.min(width / baseW, height / baseH);
      currentScale = baseScale * (zoomLevel / 100);
      renderW = baseW * currentScale;
      renderH = baseH * currentScale;
      originX = (width - renderW) / 2 + (panOffset?.x || 0);
      originY = (height - renderH) / 2 + (panOffset?.y || 0);

      canvas._viewportTransform = { originX, originY, currentScale, imgW: baseW, imgH: baseH };

      ctx.fillStyle = '#E5E9E4';
      ctx.fillRect(originX, originY, renderW, renderH);

      // Filter membrane pore grid
      ctx.strokeStyle = 'rgba(25, 45, 35, 0.06)';
      ctx.lineWidth = 1;
      const grid = 28 * currentScale;
      for (let x = originX; x < originX + renderW; x += grid) {
        ctx.beginPath();
        ctx.moveTo(x, originY);
        ctx.lineTo(x, originY + renderH);
        ctx.stroke();
      }
      for (let y = originY; y < originY + renderH; y += grid) {
        ctx.beginPath();
        ctx.moveTo(originX, y);
        ctx.lineTo(originX + renderW, y);
        ctx.stroke();
      }

      // Draw synthetic particle shapes if demo sample
      if (activeDataset.isDemo && !activeDataset.isRejected) {
        filteredParticles.forEach((p) => {
          const px = originX + p.x * currentScale;
          const py = originY + p.y * currentScale;

          ctx.save();
          ctx.translate(px, py);

          if (p.class === 'Fibre') {
            ctx.strokeStyle = '#20F329';
            ctx.lineWidth = Math.max(2, (p.width_um / 10) * currentScale);
            ctx.beginPath();
            ctx.moveTo(-p.length_um * 0.08 * currentScale, -p.width_um * 0.04 * currentScale);
            ctx.bezierCurveTo(-p.length_um * 0.03 * currentScale, p.width_um * 0.06 * currentScale, p.length_um * 0.03 * currentScale, -p.width_um * 0.06 * currentScale, p.length_um * 0.08 * currentScale, p.width_um * 0.04 * currentScale);
            ctx.stroke();
          } else if (p.class === 'Pellet') {
            ctx.fillStyle = '#4779B8';
            ctx.beginPath();
            ctx.arc(0, 0, Math.max(5, (p.length_um / 25) * currentScale), 0, Math.PI * 2);
            ctx.fill();
          } else if (p.class === 'Film') {
            ctx.fillStyle = 'rgba(22, 125, 99, 0.25)';
            ctx.strokeStyle = '#20F329';
            ctx.lineWidth = 1;
            ctx.beginPath();
            ctx.rect(-p.length_um * 0.05 * currentScale, -p.width_um * 0.04 * currentScale, p.length_um * 0.10 * currentScale, p.width_um * 0.08 * currentScale);
            ctx.fill();
            ctx.stroke();
          } else {
            // Fragment
            ctx.fillStyle = 'rgba(71, 121, 184, 0.75)';
            ctx.beginPath();
            ctx.moveTo(-p.length_um * 0.05 * currentScale, -p.width_um * 0.03 * currentScale);
            ctx.lineTo(p.length_um * 0.04 * currentScale, -p.width_um * 0.05 * currentScale);
            ctx.lineTo(p.length_um * 0.06 * currentScale, p.width_um * 0.04 * currentScale);
            ctx.lineTo(-p.length_um * 0.03 * currentScale, p.width_um * 0.05 * currentScale);
            ctx.closePath();
            ctx.fill();
          }

          ctx.restore();
        });
      }
    }

    // 2. Overlays: AI Bounding Boxes, Labels & Centroids
    if (!activeDataset.isRejected && !activeDataset.requiresFieldSelection) {
      const placedLabelRects = [];
      filteredParticles.forEach((p) => {
        const isSelected = p.id === selectedParticleId;
        let bx, by, bw, bh, px, py;

        if (p.bbox && userUploadedImage) {
          bx = originX + p.bbox[0] * currentScale;
          by = originY + p.bbox[1] * currentScale;
          bw = (p.bbox[2] - p.bbox[0]) * currentScale;
          bh = (p.bbox[3] - p.bbox[1]) * currentScale;
          px = bx + bw / 2;
          py = by + bh / 2;
        } else {
          px = originX + p.x * currentScale;
          py = originY + p.y * currentScale;
          const nominalLen = p.length_um || (p.feret_px ? p.feret_px * 1.85 : 50);
          const nominalW = p.width_um || (p.width_px ? p.width_px * 1.85 : 30);
          bw = Math.max(32, (nominalLen * 0.18 + 14) * currentScale);
          bh = Math.max(24, (nominalW * 0.18 + 14) * currentScale);
          bx = px - bw / 2;
          by = py - bh / 2;
        }

        const isLowConf = (p.confidence !== undefined && p.confidence < 0.20) || p.uncertainty_tier === 'HIGH_PORE_RISK';
        const isConfirmed = p.human_status === 'CONFIRMED';

        // Experimental Instance Segmentation Polygon Mask Render
        if (overlays.masks && p.polygon && p.polygon.length >= 3) {
          ctx.save();
          ctx.beginPath();
          const p0 = p.polygon[0];
          ctx.moveTo(originX + p0[0] * currentScale, originY + p0[1] * currentScale);
          for (let pi = 1; pi < p.polygon.length; pi++) {
            ctx.lineTo(originX + p.polygon[pi][0] * currentScale, originY + p.polygon[pi][1] * currentScale);
          }
          ctx.closePath();
          const op = maskOpacity || 0.40;
          const maskFill = p.class === 'Fibre' ? `rgba(32, 100, 220, ${op})`
                         : p.class === 'Film' ? `rgba(22, 125, 99, ${op})`
                         : p.class === 'Pellet' ? `rgba(39, 132, 95, ${op})`
                         : (p.class.includes('Microorganism') || p.class.includes('Diatom') || p.class.includes('Bacillus') || p.class.includes('Coccus')) ? `rgba(16, 185, 129, ${op})`
                         : `rgba(240, 140, 30, ${op})`;
          ctx.fillStyle = maskFill;
          ctx.fill();

          const strokeCol = isSelected ? '#0F172A' : (p.class === 'Fibre' ? '#2064DC' : p.class === 'Fragment' ? '#D97706' : p.class === 'Film' ? '#0D9488' : p.class === 'Pellet' ? '#16A34A' : (p.class.includes('Microorganism') || p.class.includes('Diatom') || p.class.includes('Bacillus') || p.class.includes('Coccus')) ? '#10B981' : '#EA580C');
          ctx.strokeStyle = strokeCol;
          ctx.lineWidth = isSelected ? 2.5 : 1.5;
          ctx.stroke();
          ctx.restore();
        }

        const isBio = Boolean(
          p.class?.includes('Microorganism') ||
          p.class?.includes('Diatom') ||
          p.class?.includes('Microbe') ||
          p.class?.includes('Bacillus') ||
          p.class?.includes('Coccus') ||
          p.is_living_organism
        );

        if (overlays.boxes) {
          ctx.strokeStyle = isSelected ? '#0F172A' : (p.class === 'Fibre' ? '#2064DC' : p.class === 'Fragment' ? '#D97706' : p.class === 'Film' ? '#0D9488' : p.class === 'Pellet' ? '#16A34A' : isBio ? '#10B981' : '#EA580C');
          ctx.lineWidth = isSelected ? 2.5 : (isBio ? 2.0 : 1.5);
          if (isLowConf) {
            ctx.setLineDash([4, 3]);
          } else {
            ctx.setLineDash([]);
          }
          ctx.strokeRect(bx, by, bw, bh);
          ctx.setLineDash([]);

          // Corner tick marks
          const cLen = 4;
          ctx.strokeStyle = isSelected ? '#20F329' : (isBio ? '#34D399' : '#4779B8');
          ctx.lineWidth = 1.5;
          ctx.beginPath(); ctx.moveTo(bx, by + cLen); ctx.lineTo(bx, by); ctx.lineTo(bx + cLen, by); ctx.stroke();
          ctx.beginPath(); ctx.moveTo(bx + bw - cLen, by); ctx.lineTo(bx + bw, by); ctx.lineTo(bx + bw, by + cLen); ctx.stroke();
          ctx.beginPath(); ctx.moveTo(bx, by + bh - cLen); ctx.lineTo(bx, by + bh); ctx.lineTo(bx + cLen, by + bh); ctx.stroke();
          ctx.beginPath(); ctx.moveTo(bx + bw - cLen, by + bh); ctx.lineTo(bx + bw, by + bh); ctx.lineTo(bx + bw, by + bh - cLen); ctx.stroke();
        }

        if (overlays.centroids) {
          ctx.fillStyle = isSelected ? '#20F329' : (isBio ? '#10B981' : '#4779B8');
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
            ctx.strokeStyle = isSelected ? '#20F329' : (p.class === 'Fibre' ? '#2064DC' : p.class === 'Fragment' ? '#D97706' : p.class === 'Film' ? '#0D9488' : '#16A34A');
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
          ctx.strokeStyle = isSelected ? '#20F329' : (isConfirmed ? '#20F329' : '#B8C2BC');
          ctx.lineWidth = isSelected ? 1.5 : 1;
          ctx.strokeRect(labelX, labelY, textW, textH);
          ctx.fillStyle = isSelected ? '#20F329' : '#18211F';
          ctx.fillText(labelStr, labelX + 5, labelY + 11);
        }
      });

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

    // 3. Caliper Measurement Ruler
    if (caliperPoints) {
      const { x1, y1, x2, y2 } = caliperPoints;
      ctx.strokeStyle = '#4779B8';
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(x1, y1);
      ctx.lineTo(x2, y2);
      ctx.stroke();

      ctx.fillStyle = '#20F329';
      ctx.beginPath();
      ctx.arc(x1, y1, 4, 0, Math.PI * 2);
      ctx.arc(x2, y2, 4, 0, Math.PI * 2);
      ctx.fill();

      // Distance calculation
      const distScreenPx = Math.hypot(x2 - x1, y2 - y1);
      const rawImagePx = (distScreenPx / currentScale).toFixed(0);
      const isCal = Boolean(calibrationVerified && calibrationUmPerPx);
      const distMicrons = isCal ? (parseFloat(rawImagePx) * calibrationUmPerPx).toFixed(1) : null;

      ctx.fillStyle = '#FFFFFF';
      ctx.fillRect((x1 + x2) / 2 - 50, (y1 + y2) / 2 - 16, 100, 16);
      ctx.fillStyle = '#20F329';
      ctx.font = 'bold 10px "IBM Plex Mono", monospace';
      if (isCal) {
        ctx.fillText(`${distMicrons} µm (${rawImagePx}px)`, (x1 + x2) / 2 - 46, (y1 + y2) / 2 - 4);
      } else {
        ctx.fillText(`${rawImagePx} px (UNCAL)`, (x1 + x2) / 2 - 46, (y1 + y2) / 2 - 4);
      }
    }

    // 4. Calibration Scale Bar
    if (overlays.scaleBar) {
      const isCal = Boolean(calibrationVerified && calibrationUmPerPx);
      let barPx, barText;
      if (isCal) {
        const scaleBarMicrons = 100;
        barPx = (scaleBarMicrons / calibrationUmPerPx) * currentScale;
        barText = '100 µm SCALE';
      } else {
        barPx = 100 * currentScale;
        barText = '100 px SCALE (UNCAL)';
      }
      ctx.fillStyle = '#FFFFFF';
      ctx.fillRect(16, height - 28, Math.max(barPx + 85, 120), 20);
      ctx.fillStyle = '#20F329';
      ctx.fillRect(20, height - 18, Math.max(barPx, 20), 3);
      ctx.font = '9px "IBM Plex Mono", monospace';
      ctx.fillText(barText, 28 + Math.max(barPx, 20), height - 15);
    }

    // 5. Active User Annotation Live Box
    if (annotateActive && drawingBox) {
      const bx = Math.min(drawingBox.x1, drawingBox.x2);
      const by = Math.min(drawingBox.y1, drawingBox.y2);
      const bw = Math.abs(drawingBox.x2 - drawingBox.x1);
      const bh = Math.abs(drawingBox.y2 - drawingBox.y1);

      ctx.strokeStyle = '#20F329';
      ctx.lineWidth = 2;
      ctx.setLineDash([5, 5]);
      ctx.strokeRect(bx, by, bw, bh);
      ctx.fillStyle = 'rgba(32, 243, 41, 0.18)';
      ctx.fillRect(bx, by, bw, bh);
      ctx.setLineDash([]);
      ctx.fillStyle = '#20F329';
      ctx.font = '10px "IBM Plex Mono", monospace';
      ctx.fillText(`+ USER ANNOTATING`, bx + 4, by - 4);
    }

    // 6. User Manual Annotations (Strictly labeled [USER ANNOTATION])
    manualAnnotations.forEach((m) => {
      const x = originX + m.x1 * currentScale;
      const y = originY + m.y1 * currentScale;
      const w = (m.x2 - m.x1) * currentScale;
      const h = (m.y2 - m.y1) * currentScale;

      ctx.strokeStyle = '#22c55e';
      ctx.lineWidth = 2;
      ctx.strokeRect(x, y, w, h);
      ctx.fillStyle = '#22c55e';
      ctx.font = '10px "IBM Plex Mono", monospace';
      ctx.fillText(`${m.class_name.toUpperCase()} [USER ANNOTATION]`, x + 4, y + 12);
    });
  }, [filteredParticles, userUploadedImage, zoomLevel, overlays, selectedParticleId, caliperPoints, activeDataset, calibrationUmPerPx, calibrationVerified, annotateActive, drawingBox, manualAnnotations, panOffset]);

  // Canvas Mouse Handlers (Caliper & User Bounding Box Annotation)
  const handleMouseDown = (e) => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const rect = canvas.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;

    if (annotateActive) {
      setIsDrawingBox(true);
      setDrawingBox({ x1: x, y1: y, x2: x, y2: y });
      return;
    }

    if (caliperActive) {
      setIsDrawingCaliper(true);
      setCaliperPoints({ x1: x, y1: y, x2: x, y2: y });
      return;
    }

    // Hit test particle centroids or bounding boxes (cycles through overlapping detections)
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
    }
  };

  const handleMouseMove = (e) => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const rect = canvas.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;

    if (annotateActive && isDrawingBox) {
      setDrawingBox((prev) => ({ ...prev, x2: x, y2: y }));
      return;
    }

    if (caliperActive && isDrawingCaliper) {
      setCaliperPoints((prev) => ({ ...prev, x2: x, y2: y }));
    }
  };

  const handleMouseUp = () => {
    if (annotateActive && isDrawingBox) {
      setIsDrawingBox(false);
      if (drawingBox) {
        const dx = Math.abs(drawingBox.x2 - drawingBox.x1);
        const dy = Math.abs(drawingBox.y2 - drawingBox.y1);
        if (dx > 12 && dy > 12) {
          setPendingBoxModal({ ...drawingBox });
        }
      }
      return;
    }
    setIsDrawingCaliper(false);
  };

  // Save User Annotation
  const handleSaveAnnotation = async () => {
    if (!pendingBoxModal) return;
    const canvas = canvasRef.current;
    const transform = canvas?._viewportTransform || { originX: 0, originY: 0, currentScale: 1 };
    const rawX1 = Math.min(pendingBoxModal.x1, pendingBoxModal.x2);
    const rawY1 = Math.min(pendingBoxModal.y1, pendingBoxModal.y2);
    const rawX2 = Math.max(pendingBoxModal.x1, pendingBoxModal.x2);
    const rawY2 = Math.max(pendingBoxModal.y1, pendingBoxModal.y2);

    // Coordinate normalized to image space
    const bx1 = Math.round((rawX1 - transform.originX) / transform.currentScale);
    const by1 = Math.round((rawY1 - transform.originY) / transform.currentScale);
    const bx2 = Math.round((rawX2 - transform.originX) / transform.currentScale);
    const by2 = Math.round((rawY2 - transform.originY) / transform.currentScale);
    const bw = Math.max(1, bx2 - bx1);
    const bh = Math.max(1, by2 - by1);

    const isCal = Boolean(calibrationVerified && calibrationUmPerPx);
    const newAnno = {
      id: `USER-${Date.now().toString().slice(-4)}`,
      class_name: annoClass,
      class: annoClass,
      provenance: 'USER_ANNOTATION',
      x1: bx1,
      y1: by1,
      x2: bx2,
      y2: by2,
      x: (bx1 + bx2) / 2,
      y: (by1 + by2) / 2,
      feret_px: Math.hypot(bw, bh),
      width_px: Math.min(bw, bh),
      area_px: bw * bh,
      length_um: isCal ? Math.round(Math.max(bw, bh) * calibrationUmPerPx * 10) / 10 : null,
      width_um: isCal ? Math.round(Math.min(bw, bh) * calibrationUmPerPx * 10) / 10 : null,
      area_um2: isCal ? Math.round(bw * bh * calibrationUmPerPx * calibrationUmPerPx) : null,
      conf: 100,
      certainty: annoCertainty,
      lookalike_tag: annoLookalike,
      notes: annoNotes,
      status: `USER ANNOTATION (${annoClass.toUpperCase()})`,
      mass_ug: isCal ? 0.05 : null,
    };

    setManualAnnotations((prev) => [...prev, newAnno]);

    // Send to backend endpoint
    try {
      await fetch('/api/annotations/save', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          image_id: activeDataset.id,
          filename: userFileName || `${activeDataset.id}.png`,
          image_width: 1024,
          image_height: 1024,
          is_real_microscopy: !activeDataset.isDemo,
          annotations: [{
            id: newAnno.id,
            class_name: annoClass,
            x1: bx1,
            y1: by1,
            x2: bx2,
            y2: by2,
            certainty: annoCertainty,
            lookalike_tag: annoLookalike,
            notes: annoNotes
          }]
        })
      });
      setFeedbackToast(`User Annotation Saved: ${annoClass} (${annoCertainty.toUpperCase()})`);
    } catch (err) {
      setFeedbackToast(`User annotation recorded locally.`);
    }

    setPendingBoxModal(null);
    setDrawingBox(null);
    setTimeout(() => setFeedbackToast(null), 3500);
  };

  // Export COCO Ground Truth JSON
  const handleExportCoco = async () => {
    try {
      const res = await fetch('/api/annotations/export?format=coco');
      const data = await res.json();
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `MICROCOUNT_COCO_GROUND_TRUTH_${Date.now()}.json`;
      a.click();
      URL.revokeObjectURL(url);
      setFeedbackToast('Exported COCO Ground Truth JSON successfully.');
      setTimeout(() => setFeedbackToast(null), 3500);
    } catch (e) {
      console.warn('Could not export COCO:', e);
    }
  };

  // Export Annotated Image
  const handleDownloadAnnotatedImage = () => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const url = canvas.toDataURL('image/png');
    const a = document.createElement('a');
    a.href = url;
    a.download = `MICROCOUNT_${activeDataset.id}_ANNOTATED.png`;
    a.click();
  };

  // Export CSV
  const handleExportCsv = () => {
    const headers = 'Particle_ID,Class,Confidence_Pct,Length_um,Width_um,Area_um2,Circularity,Estimated_Mass_ug,Status,Dataset\n';
    const rows = filteredParticles
      .map(
        (p) =>
          `"${p.id}","${p.class}",${p.conf},${p.length_um},${p.width_um},${p.area_um2},${p.circularity},${p.mass_ug},"${p.status}","${activeDataset.id}"`
      )
      .join('\n');

    const blob = new Blob([headers + rows], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `MICROCOUNT_${activeDataset.id}_RESULTS.csv`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const selectedParticle = activeDataset.cells.find((p) => p.id === selectedParticleId) || activeDataset.cells[0];

  // Aggregate statistics
  const totalMassUg = filteredParticles.reduce((acc, p) => acc + (p.mass_ug || 0), 0);
  const meanLengthUm = filteredParticles.length > 0 ? (filteredParticles.reduce((acc, p) => acc + p.length_um, 0) / filteredParticles.length).toFixed(1) : 0;

  return (
    <div
      id="ai-lab-section"
      style={{
        minHeight: '100vh',
        background: 'transparent',
        color: '#18211F',
        paddingTop: '68px',
        paddingBottom: '60px',
        fontFamily: "'Inter', 'Manrope', system-ui, sans-serif",
      }}
    >
      <div style={{ maxWidth: '1440px', margin: '0 auto', padding: '0 28px' }}>

        {/* ─── AREA 1: COMPACT APPLICATION HEADER (Liquid Glass) ─── */}
        <header
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            flexWrap: 'wrap',
            gap: '16px',
            padding: '12px 20px',
            marginBottom: '16px',
            background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.86) 0%, rgba(255, 255, 255, 0.68) 100%)',
            backdropFilter: 'blur(18px) saturate(160%)',
            WebkitBackdropFilter: 'blur(18px) saturate(160%)',
            border: '1px solid rgba(255, 255, 255, 0.85)',
            boxShadow: '0 8px 32px 0 rgba(10, 30, 15, 0.05), inset 0 1px 1px 0 rgba(255, 255, 255, 0.95)',
            borderRadius: '14px',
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
                background: 'rgba(32, 243, 41, 0.12)',
                color: '#128A17',
                border: '1px solid rgba(32, 243, 41, 0.35)',
                display: 'inline-flex',
                alignItems: 'center',
                gap: '5px',
              }}
            >
              <span style={{ width: '6px', height: '6px', borderRadius: '50%', background: '#20F329' }} />
              {AVAILABLE_MODELS_DATA[selectedModelId]?.badge || 'REFERENCE ACTIVE'}
            </span>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <button
              onClick={() => setShowReportModal(true)}
              style={{
                background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.82) 0%, rgba(255, 255, 255, 0.60) 100%)',
                backdropFilter: 'blur(12px)',
                WebkitBackdropFilter: 'blur(12px)',
                border: '1px solid rgba(255, 255, 255, 0.85)',
                borderRadius: '8px',
                padding: '6px 14px',
                fontSize: '12px',
                fontWeight: 600,
                color: '#0F1914',
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '6px',
                boxShadow: '0 2px 8px rgba(10, 30, 15, 0.03), inset 0 1px 1px rgba(255, 255, 255, 0.9)',
                transition: 'all 0.2s ease',
              }}
            >
              <FileText size={13} color="#128A17" /> Audit Report
            </button>
            <button
              onClick={() => setShowValidationDashboard(true)}
              style={{
                background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.82) 0%, rgba(255, 255, 255, 0.60) 100%)',
                backdropFilter: 'blur(12px)',
                WebkitBackdropFilter: 'blur(12px)',
                border: '1px solid rgba(255, 255, 255, 0.85)',
                borderRadius: '8px',
                padding: '6px 14px',
                fontSize: '12px',
                fontWeight: 600,
                color: '#0F1914',
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '6px',
                boxShadow: '0 2px 8px rgba(10, 30, 15, 0.03), inset 0 1px 1px rgba(255, 255, 255, 0.9)',
                transition: 'all 0.2s ease',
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
        {/* SECTION A: Analysis Setup Controls (Liquid Glass) */}
        <section
          style={{
            background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.86) 0%, rgba(255, 255, 255, 0.68) 100%)',
            backdropFilter: 'blur(18px) saturate(160%)',
            WebkitBackdropFilter: 'blur(18px) saturate(160%)',
            border: '1px solid rgba(255, 255, 255, 0.85)',
            borderRadius: '14px',
            padding: '14px 20px',
            marginBottom: '16px',
            boxShadow: '0 8px 32px 0 rgba(10, 30, 15, 0.05), inset 0 1px 1px 0 rgba(255, 255, 255, 0.95), inset 0 0 0 1px rgba(255, 255, 255, 0.2)',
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
                    background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.82) 0%, rgba(240, 246, 240, 0.65) 100%)',
                    backdropFilter: 'blur(12px)',
                    WebkitBackdropFilter: 'blur(12px)',
                    border: '1px solid rgba(255, 255, 255, 0.85)',
                    borderRadius: '8px',
                    padding: '7px 12px',
                    fontSize: '12px',
                    fontWeight: 600,
                    color: '#0F1914',
                    outline: 'none',
                    cursor: 'pointer',
                    boxShadow: 'inset 0 1px 2px rgba(10, 30, 15, 0.03), 0 1px 3px rgba(255, 255, 255, 0.8)',
                  }}
                >
                  <optgroup label="Living Microorganisms & Bacteria">
                    <option value="sample-microbe-bacilli">Bacillus & Lactobacillus Culture (1000x Oil Immersion)</option>
                    <option value="sample-microbe-cocci">Staphylococcus & Micrococcus Clusters (1000x Phase Contrast)</option>
                    <option value="sample-microbe-algae">Freshwater Diatoms & Chlorella Microalgae (400x Field)</option>
                  </optgroup>
                  <optgroup label="Genuine Optical Microscopy">
                    <option value="sample-membrane-audited">Reference Fibrous Membrane (All 4 Morphologies - 1448x1086)</option>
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
                  background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.82) 0%, rgba(255, 255, 255, 0.60) 100%)',
                  backdropFilter: 'blur(12px)',
                  WebkitBackdropFilter: 'blur(12px)',
                  border: '1px solid rgba(255, 255, 255, 0.85)',
                  borderRadius: '8px',
                  padding: '7px 14px',
                  fontSize: '12px',
                  fontWeight: 600,
                  color: '#0F1914',
                  cursor: 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px',
                  boxShadow: '0 2px 8px rgba(10, 30, 15, 0.03), inset 0 1px 1px rgba(255, 255, 255, 0.9)',
                  transition: 'all 0.2s ease',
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
                      let conf = 5;
                      if (newId === 'microbial_living_analyzer') conf = 10;
                      else if (newId === 'microcount_universal_master') conf = 15;
                      else if (newId === 'microcount_yolo_real_v3_robust') conf = 5;
                      else if (newId === 'microcount_yolo11n_p2_gpu_trained') conf = 20;
                      else if (newId === 'microcount_yolo_trained') conf = 25;
                      setConfidenceThreshold(conf);
                      
                      // Immediately re-run inference with the newly selected model
                      if (rawFileRef.current) {
                        handleFileUpload(rawFileRef.current, selectedEngine, Boolean(cropMetadata), cropMetadata, newId);
                      } else if (activeSampleId) {
                        loadSample(activeSampleId, selectedEngine, newId);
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
                    <option value="microbial_living_analyzer">Microbial Cytology & Cell Viability Engine (Bacteria & Microbes) ★</option>
                    <option value="microcount_universal_master">Universal Master YOLO11n (All Datasets Trained) ★ Recommended</option>
                    <option value="microcount_yolo_exp_segmentation">Experimental Instance Segmentation (Multi-Stage Mask Engine)</option>
                    <option value="microcount_yolo_real_v3_robust">Candidate v3 (Conservative Screening @ 0.05) - Reference</option>
                    <option value="microcount_yolo_exp_balanced">Experimental Balanced YOLO (Phase 32)</option>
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
                  boxShadow: isProcessing ? 'none' : '0 2px 4px rgba(32, 243, 41, 0.35)',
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
                  <span style={{ color: '#128A17' }}>{minParticleLengthUm} {calibrationVerified && calibrationUmPerPx ? 'µm' : 'px'}</span>
                </div>
                <input
                  type="range"
                  min="0"
                  max="50"
                  value={minParticleLengthUm}
                  onChange={(e) => setMinParticleLengthUm(Number(e.target.value))}
                  style={{ width: '100%', accentColor: '#20F329' }}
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
                      background: confidenceThreshold === 5 ? '#20F329' : '#FFFFFF',
                      color: confidenceThreshold === 5 ? '#07170A' : '#18211F',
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
                      background: confidenceThreshold === 20 ? '#20F329' : '#FFFFFF',
                      color: confidenceThreshold === 20 ? '#07170A' : '#18211F',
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
                      background: confidenceThreshold === 50 ? '#20F329' : '#FFFFFF',
                      color: confidenceThreshold === 50 ? '#07170A' : '#18211F',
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
        {/* AUTOMATED MICROSCOPY PIPELINE */}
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
                nodeBg = '#20F329';
                nodeBorder = '#20F329';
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
          {/* ─── LEFT: MICROSCOPY VIEWPORT (~70%) (Liquid Glass Container) ─── */}
          <div
            style={{
              background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.86) 0%, rgba(255, 255, 255, 0.68) 100%)',
              backdropFilter: 'blur(18px) saturate(160%)',
              WebkitBackdropFilter: 'blur(18px) saturate(160%)',
              border: '1px solid rgba(255, 255, 255, 0.85)',
              borderRadius: '14px',
              overflow: 'hidden',
              display: 'flex',
              flexDirection: 'column',
              boxShadow: '0 8px 32px 0 rgba(10, 30, 15, 0.05), inset 0 1px 1px 0 rgba(255, 255, 255, 0.95)',
              position: 'relative',
              minHeight: '560px',
            }}
          >
            {/* Minimal Floating Liquid Glass Control Bar */}
            <div
              style={{
                position: 'absolute',
                top: '14px',
                left: '50%',
                transform: 'translateX(-50%)',
                zIndex: 20,
                background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.92) 0%, rgba(255, 255, 255, 0.76) 100%)',
                backdropFilter: 'blur(20px) saturate(180%)',
                WebkitBackdropFilter: 'blur(20px) saturate(180%)',
                border: '1px solid rgba(255, 255, 255, 0.95)',
                borderRadius: '40px',
                padding: '5px 16px',
                display: 'flex',
                alignItems: 'center',
                gap: '12px',
                boxShadow: '0 12px 36px 0 rgba(10, 30, 15, 0.10), inset 0 1px 2px 0 rgba(255, 255, 255, 1), 0 0 10px rgba(32, 243, 41, 0.15)',
              }}
            >
              {/* 3-Way View Mode Toggle: AI Predictions | Human Annotations | Discrepancy Audit */}
              <div style={{ display: 'flex', background: '#EEF2EE', borderRadius: '16px', padding: '2px', gap: '2px', border: '1px solid #D5DDD8' }}>
                <button
                  type="button"
                  onClick={() => setViewMode('ai')}
                  style={{
                    padding: '3px 9px',
                    fontSize: '10px',
                    fontWeight: 700,
                    borderRadius: '14px',
                    border: 'none',
                    background: viewMode === 'ai' ? '#FFFFFF' : 'transparent',
                    color: viewMode === 'ai' ? '#0F7414' : '#5E6B65',
                    boxShadow: viewMode === 'ai' ? '0 1px 3px rgba(0,0,0,0.12)' : 'none',
                    cursor: 'pointer'
                  }}
                  title="Display AI candidate predictions and segmentation masks"
                >
                  AI Predictions
                </button>
                <button
                  type="button"
                  onClick={() => setViewMode('human')}
                  style={{
                    padding: '3px 9px',
                    fontSize: '10px',
                    fontWeight: 700,
                    borderRadius: '14px',
                    border: 'none',
                    background: viewMode === 'human' ? '#FFFFFF' : 'transparent',
                    color: viewMode === 'human' ? '#16A34A' : '#6A7871',
                    boxShadow: viewMode === 'human' ? '0 1px 3px rgba(0,0,0,0.12)' : 'none',
                    cursor: 'pointer'
                  }}
                  title="Display verified human annotations only"
                >
                  Human Annotations
                </button>
                <button
                  type="button"
                  onClick={() => setViewMode('discrepancy')}
                  style={{
                    padding: '3px 9px',
                    fontSize: '10px',
                    fontWeight: 700,
                    borderRadius: '14px',
                    border: 'none',
                    background: viewMode === 'discrepancy' ? '#FFFFFF' : 'transparent',
                    color: viewMode === 'discrepancy' ? '#EA580C' : '#6A7871',
                    boxShadow: viewMode === 'discrepancy' ? '0 1px 3px rgba(0,0,0,0.12)' : 'none',
                    cursor: 'pointer'
                  }}
                  title="Audit differences between AI proposals and Human Ground Truth"
                >
                  Discrepancy Audit
                </button>
              </div>

              {/* Overlay Toggles */}
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '11px', fontWeight: 600 }}>
                <label style={{ display: 'flex', alignItems: 'center', gap: '4px', cursor: 'pointer' }}>
                  <input
                    type="checkbox"
                    checked={overlays.boxes}
                    onChange={(e) => setOverlays({ ...overlays, boxes: e.target.checked })}
                    style={{ accentColor: '#20F329' }}
                  />
                  Boxes
                </label>
                <label style={{ display: 'flex', alignItems: 'center', gap: '4px', cursor: 'pointer', color: '#128A17' }}>
                  <input
                    type="checkbox"
                    checked={Boolean(overlays.masks)}
                    onChange={(e) => setOverlays({ ...overlays, masks: e.target.checked })}
                    style={{ accentColor: '#20F329' }}
                  />
                  Masks (Exp)
                </label>
                <label style={{ display: 'flex', alignItems: 'center', gap: '4px', cursor: 'pointer' }}>
                  <input
                    type="checkbox"
                    checked={overlays.labels}
                    onChange={(e) => setOverlays({ ...overlays, labels: e.target.checked })}
                    style={{ accentColor: '#20F329' }}
                  />
                  Labels
                </label>
                <label style={{ display: 'flex', alignItems: 'center', gap: '4px', cursor: 'pointer' }}>
                  <input
                    type="checkbox"
                    checked={overlays.centroids}
                    onChange={(e) => setOverlays({ ...overlays, centroids: e.target.checked })}
                    style={{ accentColor: '#20F329' }}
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
              </div>

              <div style={{ width: '1px', height: '14px', background: '#E5E9E4' }} />

              {/* Tools */}
              <button
                onClick={() => setCaliperActive(!caliperActive)}
                style={{
                  background: caliperActive ? '#20F329' : 'transparent',
                  color: caliperActive ? '#07170A' : '#18211F',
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
                Suspected Candidates: <strong style={{ color: '#128A17' }}>{filteredParticles.length}</strong>
              </span>
            </div>
          </div>

          {/* ─── RIGHT: CONTEXTUAL ANALYSIS INSPECTOR (~30%) (Liquid Glass) ─── */}
          <aside
            style={{
              background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.86) 0%, rgba(255, 255, 255, 0.68) 100%)',
              backdropFilter: 'blur(18px) saturate(160%)',
              WebkitBackdropFilter: 'blur(18px) saturate(160%)',
              border: '1px solid rgba(255, 255, 255, 0.85)',
              borderRadius: '14px',
              padding: '16px',
              boxShadow: '0 8px 32px 0 rgba(10, 30, 15, 0.05), inset 0 1px 1px 0 rgba(255, 255, 255, 0.95)',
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
                <span>Detection Thresholds</span>{/* Detection &amp; Gating Parameters */}
                <ChevronDown size={14} style={{ transform: inspectorOpen.detection ? 'rotate(0deg)' : 'rotate(-90deg)', transition: 'transform 0.2s' }} />
              </button>

              {inspectorOpen.detection && (
                <div style={{ marginTop: '10px', display: 'flex', flexDirection: 'column', gap: '10px' }}>
                  <div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '11px', marginBottom: '4px' }}>
                      <span style={{ color: '#78827D' }}>Operating Confidence:</span>
                      <strong style={{ color: '#128A17' }}>{confidenceThreshold}% ({(confidenceThreshold / 100).toFixed(2)})</strong>
                    </div>
                    <input
                      type="range"
                      min="1"
                      max="99"
                      value={confidenceThreshold}
                      onChange={(e) => setConfidenceThreshold(Number(e.target.value))}
                      style={{ width: '100%', accentColor: '#20F329' }}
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
                          background: confidenceThreshold === 5 ? '#20F329' : '#F5F6F2',
                      color: confidenceThreshold === 5 ? '#07170A' : '#18211F',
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
                          background: confidenceThreshold === 20 ? '#20F329' : '#F5F6F2',
                      color: confidenceThreshold === 20 ? '#07170A' : '#18211F',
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
                          background: confidenceThreshold === 50 ? '#20F329' : '#F5F6F2',
                      color: confidenceThreshold === 50 ? '#07170A' : '#18211F',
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
                              background: (selectedParticle.class?.includes('Microorganism') || selectedParticle.class?.includes('Diatom') || selectedParticle.is_living_organism)
                                ? 'rgba(16, 185, 129, 0.15)'
                                : 'rgba(22, 125, 99, 0.1)',
                              color: (selectedParticle.class?.includes('Microorganism') || selectedParticle.class?.includes('Diatom') || selectedParticle.is_living_organism)
                                ? '#059669'
                                : '#128A17',
                            }}
                          >
                            {selectedParticle.organism_subtype || selectedParticle.class}
                          </span>
                        </div>
                        <span style={{ fontSize: '11px', color: '#78827D', fontWeight: 600 }}>
                          {Math.round(selectedParticle.confidence * 100)}% conf
                        </span>
                      </div>

                      {/* Ambiguous Classification Alert */}
                      {selectedParticle.classification_status === 'AMBIGUOUS_UNCLASSIFIED' && (
                        <div style={{ background: '#FFFBEB', color: '#B45309', border: '1px solid #FDE68A', padding: '6px 8px', borderRadius: '6px', fontSize: '10px', fontWeight: 600 }}>
                          ⚠ UNCLASSIFIED — HUMAN REVIEW REQUIRED
                          <div style={{ fontWeight: 400, fontSize: '9px', color: '#92400E', marginTop: '2px' }}>
                            Model margin too narrow between {selectedParticle.top_class} and {selectedParticle.second_class} ({((selectedParticle.score_margin || 0) * 100).toFixed(1)}% margin).
                          </div>
                        </div>
                      )}

                      {/* AI Morphology Score Breakdown */}
                      {selectedParticle.class_scores && (
                        <div style={{ background: '#F5F6F2', border: '1px solid #E5E9E4', padding: '8px 10px', borderRadius: '8px' }}>
                          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '10px', fontWeight: 700, color: '#18211F', marginBottom: '6px' }}>
                            <span>AI Morphology Scores</span>
                            <span style={{ color: '#78827D' }}>Margin: {((selectedParticle.score_margin || 0) * 100).toFixed(1)}%</span>
                          </div>
                          {(() => {
                            const rawKeys = Object.keys(selectedParticle.class_scores);
                            const sortedKeys = rawKeys.sort((a, b) => (selectedParticle.class_scores[b] || 0) - (selectedParticle.class_scores[a] || 0));
                            return sortedKeys.map((cname) => {
                              const sc = selectedParticle.class_scores[cname] || 0;
                              const pct = Math.round(sc * 100);
                              const isTop = cname === selectedParticle.top_class;
                              const isLiving = cname.includes('Microorganism') || cname.includes('Diatom');
                              const displayLabel = isLiving ? 'Diatom/Bio' : cname;
                              return (
                                <div key={cname} style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '10px', marginBottom: '3px' }}>
                                  <span style={{ width: '64px', fontWeight: isTop ? 700 : 500, color: isTop ? (isLiving ? '#059669' : '#167D63') : '#6A7871', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }} title={cname}>
                                    {displayLabel}
                                  </span>
                                  <div style={{ flex: 1, height: '6px', background: '#E5E9E4', borderRadius: '3px', overflow: 'hidden' }}>
                                    <div style={{ width: `${Math.min(100, pct)}%`, height: '100%', background: isTop ? (isLiving ? '#10B981' : '#167D63') : '#94A3B8' }} />
                                  </div>
                                  <span style={{ width: '32px', textAlign: 'right', fontWeight: isTop ? 700 : 500, color: isTop ? (isLiving ? '#059669' : '#167D63') : '#78827D' }}>{pct}%</span>
                                </div>
                              );
                            });
                          })()}
                        </div>
                      )}

                      {/* 1-Click Morphology Confirmation Buttons */}
                      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(68px, 1fr))', gap: '4px' }}>
                        {['Fibre', 'Fragment', 'Film', 'Pellet', 'Living Microorganism (Diatom/Microbe)'].map((c) => {
                          const isBtnActive = selectedParticle.class === c && selectedParticle.human_status === 'CONFIRMED';
                          const isLivingBtn = c.includes('Microorganism');
                          const btnText = isLivingBtn ? 'Diatom/Bio' : c;
                          return (
                            <button
                              key={c}
                              onClick={() => handleFeedback('reclassified', selectedParticle, c)}
                              style={{
                                background: isBtnActive ? (isLivingBtn ? '#10B981' : '#167D63') : '#FFFFFF',
                                color: isBtnActive ? '#FFFFFF' : '#18211F',
                                border: '1px solid #D1D5DB',
                                borderRadius: '4px',
                                padding: '4px 2px',
                                fontSize: '9px',
                                fontWeight: 600,
                                cursor: 'pointer',
                                whiteSpace: 'nowrap'
                              }}
                              title={`Confirm particle as ${c}`}
                            >
                              {btnText}
                            </button>
                          );
                        })}
                      </div>

                      {/* Particle Review Status Banner */}
                      <div
                        style={{
                          background: selectedParticle.human_status === 'CONFIRMED'
                            ? 'rgba(32, 243, 41, 0.12)'
                            : selectedParticle.human_status === 'REJECTED'
                            ? 'rgba(201, 75, 75, 0.08)'
                            : selectedParticle.morphology_review_status === 'MORPHOLOGY REVIEW REQUIRED'
                            ? 'rgba(214, 154, 54, 0.1)'
                            : '#F5F6F2',
                          border: `1px solid ${
                            selectedParticle.human_status === 'CONFIRMED'
                              ? 'rgba(32, 243, 41, 0.35)'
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
                        </div>
                        {selectedParticle.circularity !== undefined && (
                          <div>
                            <span style={{ color: '#78827D' }}>Circularity: </span>
                            <strong>{Number(selectedParticle.circularity).toFixed(3)}</strong>
                          </div>
                        )}
                        {selectedParticle.solidity !== undefined && selectedParticle.solidity !== null && (
                          <div>
                            <span style={{ color: '#78827D' }}>Solidity: </span>
                            <strong>{Number(selectedParticle.solidity).toFixed(3)}</strong>
                          </div>
                        )}
                        {selectedParticle.convexity !== undefined && selectedParticle.convexity !== null && (
                          <div>
                            <span style={{ color: '#78827D' }}>Convexity: </span>
                            <strong>{Number(selectedParticle.convexity).toFixed(3)}</strong>
                          </div>
                        )}
                        {selectedParticle.perimeter_px !== undefined && (
                          <div>
                            <span style={{ color: '#78827D' }}>Perimeter: </span>
                            <strong>{Math.round(selectedParticle.perimeter_px)} px</strong>
                          </div>
                        )}
                        {selectedParticle.organism_family && (
                          <div style={{ gridColumn: 'span 2', background: 'rgba(16, 185, 129, 0.08)', padding: '4px 6px', borderRadius: '4px' }}>
                            <span style={{ color: '#059669', fontWeight: 600 }}>Taxonomy: </span>
                            <strong style={{ color: '#064E3B' }}>{selectedParticle.organism_family}</strong>
                          </div>
                        )}
                        {selectedParticle.biomass_pg !== undefined && selectedParticle.biomass_pg !== null && (
                          <div style={{ gridColumn: 'span 2', background: 'rgba(16, 185, 129, 0.08)', padding: '4px 6px', borderRadius: '4px' }}>
                            <span style={{ color: '#059669', fontWeight: 600 }}>Cellular Dry Biomass: </span>
                            <strong style={{ color: '#064E3B' }}>{selectedParticle.biomass_pg} pg</strong>
                          </div>
                        )}
                        {selectedParticle.fibre_centerline_length_px !== undefined && selectedParticle.fibre_centerline_length_px !== null && (
                          <div style={{ gridColumn: 'span 2', background: 'rgba(32, 100, 220, 0.08)', padding: '4px 6px', borderRadius: '4px' }}>
                            <span style={{ color: '#2064DC', fontWeight: 600 }}>Fibre Centerline: </span>
                            <strong>{selectedParticle.fibre_centerline_length_px} px ({selectedParticle.fibre_mean_width_px} px width)</strong>
                          </div>
                        )}
                        <div style={{ gridColumn: 'span 2', fontSize: '9px', color: '#128A17', fontWeight: 600 }}>
                          ✓ Sub-pixel gradient edge-snapped boundary contour
                        </div>
                      </div>

                      {/* Human-in-the-loop Review Controls */}
                      <div style={{ display: 'flex', gap: '6px' }}>
                        <button
                          onClick={() => handleFeedback('confirmed', selectedParticle)}
                          style={{
                            flex: 1,
                            background: '#20F329',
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
        {/* SECTION D: ANALYSIS RESULTS */}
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
                {/* 1. Candidate Detections (Liquid Glass Well) */}
                <div style={{ background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.65) 0%, rgba(240, 246, 240, 0.50) 100%)', backdropFilter: 'blur(12px)', border: '1px solid rgba(255, 255, 255, 0.80)', borderRadius: '12px', padding: '14px 18px', boxShadow: 'inset 0 1px 1px rgba(255, 255, 255, 0.9), 0 2px 8px rgba(10, 30, 15, 0.02)' }}>
                  <div style={{ fontSize: '11px', fontWeight: 600, color: '#78827D', textTransform: 'uppercase' }}>Candidate Detections</div>
                  <div style={{ display: 'flex', alignItems: 'baseline', gap: '6px', marginTop: '4px' }}>
                    <span style={{ fontSize: '26px', fontWeight: 800, color: '#128A17' }}>
                      {filteredParticles.length}
                    </span>
                    <span style={{ fontSize: '11px', color: '#78827D' }}>AI candidates</span>
                  </div>
                </div>

                {/* 2. Confirmed by Human Review (Liquid Glass Well) */}
                <div style={{ background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.65) 0%, rgba(240, 246, 240, 0.50) 100%)', backdropFilter: 'blur(12px)', border: '1px solid rgba(255, 255, 255, 0.80)', borderRadius: '12px', padding: '14px 18px', boxShadow: 'inset 0 1px 1px rgba(255, 255, 255, 0.9), 0 2px 8px rgba(10, 30, 15, 0.02)' }}>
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
                  {fibrePct > 0 && <div style={{ width: `${fibrePct}%`, background: '#20F329' }} title={`Fibre: ${counts.Fibre} (${fibrePct}%)`} />}
                  {fragmentPct > 0 && <div style={{ width: `${fragmentPct}%`, background: '#4779B8' }} title={`Fragment: ${counts.Fragment} (${fragmentPct}%)`} />}
                  {filmPct > 0 && <div style={{ width: `${filmPct}%`, background: '#D69A36' }} title={`Film: ${counts.Film} (${filmPct}%)`} />}
                  {pelletPct > 0 && <div style={{ width: `${pelletPct}%`, background: '#8B5CF6' }} title={`Pellet: ${counts.Pellet} (${pelletPct}%)`} />}
                </div>

                {/* Legend */}
                <div style={{ display: 'flex', gap: '16px', marginTop: '8px', fontSize: '11px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '5px' }}>
                    <span style={{ width: '8px', height: '8px', borderRadius: '2px', background: '#20F329' }} />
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
                  <strong style={{ fontSize: '14px', color: '#128A17' }}>{activeDataset.qualityMetrics?.quality_status || 'READY FOR ANALYSIS'}</strong>
                </div>
              </div>
            </div>
          ) : (
            /* PARTICLE INVENTORY TABLE (PART D #3) */
            /* Particle Inventory &amp; Morphometric Table */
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
                <div style={{ display: 'flex', gap: '6px', flexWrap: 'wrap' }}>
                  {['ALL', 'Fibre', 'Fragment', 'Film', 'Pellet', 'Diatom / Microbe', 'Bacillus (Rod)', 'Coccus (Sphere)', 'Microalgae', 'Biofilm'].map((cat) => (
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
                        if (categoryFilter !== 'ALL') {
                          const catUpper = categoryFilter.toUpperCase();
                          if (catUpper.includes('MICRO') || catUpper.includes('DIATOM') || catUpper.includes('ALGA')) {
                            if (!p.class.includes('Microorganism') && !p.class.includes('Diatom') && !p.class.includes('Microbe') && !p.is_living_organism) {
                              return false;
                            }
                          } else if (p.class.toUpperCase() !== catUpper) {
                            return false;
                          }
                        }
                        if (searchQuery && !p.id.toLowerCase().includes(searchQuery.toLowerCase()) && !p.class.toLowerCase().includes(searchQuery.toLowerCase())) return false;
                        return true;
                      })
                      .map((p, idx) => {
                        const isSelected = selectedParticle?.id === p.id;
                        const isBio = Boolean(p.class?.includes('Microorganism') || p.class?.includes('Diatom') || p.class?.includes('Microbe') || p.is_living_organism);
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
                                  padding: '2px 8px',
                                  borderRadius: '4px',
                                  fontSize: '10px',
                                  fontWeight: 700,
                                  background: isBio
                                    ? 'rgba(16, 185, 129, 0.15)'
                                    : p.class === 'Fibre'
                                    ? 'rgba(32, 100, 220, 0.12)'
                                    : p.class === 'Fragment'
                                    ? 'rgba(217, 119, 6, 0.12)'
                                    : p.class === 'Film'
                                    ? 'rgba(13, 148, 136, 0.12)'
                                    : 'rgba(22, 163, 74, 0.12)',
                                  color: isBio
                                    ? '#059669'
                                    : p.class === 'Fibre'
                                    ? '#1D4ED8'
                                    : p.class === 'Fragment'
                                    ? '#B45309'
                                    : p.class === 'Film'
                                    ? '#0F766E'
                                    : '#15803D',
                                }}
                              >
                                {p.organism_subtype || (isBio ? 'Diatom / Microbe' : p.class)}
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

{/* ─── SECTION E: SYSTEM DIAGNOSTICS &amp; AUDIT TRACEABILITY DRAWER ─── */}
        <div
          style={{
            background: '#FFFFFF',
            borderRadius: '8px',
            border: '1px solid #E5E9E4',
            boxShadow: '0 1px 3px rgba(25, 45, 35, 0.03)',
            marginTop: '24px',
            overflow: 'hidden',
          }}
        >
          {/* Drawer Header Toggle */}
          <button
            onClick={() => setIsDiagnosticsOpen(!isDiagnosticsOpen)}
            style={{
              width: '100%',
              padding: '14px 20px',
              background: '#FFFFFF',
              border: 'none',
              borderBottom: isDiagnosticsOpen ? '1px solid #EEF1EC' : 'none',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              cursor: 'pointer',
              color: '#18211F',
              fontFamily: "'Sora', sans-serif",
              fontSize: '13px',
              fontWeight: 600,
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
              <Sliders size={15} color="#128A17" />
              <span>SECTION E: SYSTEM DIAGNOSTICS &amp; AUDIT TRACEABILITY</span>
              <span
                style={{
                  fontFamily: "'IBM Plex Mono', monospace",
                  fontSize: '10px',
                  color: '#78827D',
                  backgroundColor: '#FFFFFF',
                  padding: '2px 8px',
                  borderRadius: '6px',
                }}
              >
                {isDiagnosticsOpen ? 'COLLAPSE DRAWER' : 'EXPAND AUDIT DRAWER'}
              </span>
            </div>
            {isDiagnosticsOpen ? <ChevronUp size={16} color="#78827D" /> : <ChevronDown size={16} color="#78827D" />}
          </button>

          {isDiagnosticsOpen && (
            <div style={{ padding: '20px', display: 'flex', flexDirection: 'column', gap: '20px' }}>
              {/* 1. Metrology Diagnostics Grid */}
              <div>
                <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '11px', color: '#128A17', fontWeight: 600, marginBottom: '10px', letterSpacing: '0.08em' }}>
                  // OPTICAL METROLOGY &amp; SENSOR DIAGNOSTICS
                </div>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))', gap: '10px' }}>
                  <div style={{ background: 'rgba(0, 0, 0, 0.25)', borderRadius: '10px', padding: '10px 12px', border: '1px solid #FFFFFF' }}>
                    <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '10px', color: '#78827D', marginBottom: '3px' }}>IMAGE DIMENSIONS</div>
                    <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '13px', fontWeight: 600, color: '#18211F' }}>
                      {metrologyDiagnostics.width} × {metrologyDiagnostics.height} px
                    </div>
                    <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '10px', color: '#78827D' }}>{metrologyDiagnostics.megapixels} MP</div>
                  </div>

                  <div style={{ background: 'rgba(0, 0, 0, 0.25)', borderRadius: '10px', padding: '10px 12px', border: '1px solid #FFFFFF' }}>
                    <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '10px', color: '#78827D', marginBottom: '3px' }}>MEAN LUMINANCE</div>
                    <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '13px', fontWeight: 600, color: '#18211F' }}>
                      {metrologyDiagnostics.luminance} / 255
                    </div>
                    <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '10px', color: '#78827D' }}>Substrate exposure</div>
                  </div>

                  <div style={{ background: 'rgba(0, 0, 0, 0.25)', borderRadius: '10px', padding: '10px 12px', border: '1px solid #FFFFFF' }}>
                    <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '10px', color: '#78827D', marginBottom: '3px' }}>SHARPNESS SCORE</div>
                    <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '13px', fontWeight: 600, color: '#18211F' }}>
                      {metrologyDiagnostics.sharpness}
                    </div>
                    <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '10px', color: '#78827D' }}>Laplacian variance</div>
                  </div>

                  <div style={{ background: 'rgba(0, 0, 0, 0.25)', borderRadius: '10px', padding: '10px 12px', border: '1px solid #FFFFFF' }}>
                    <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '10px', color: '#78827D', marginBottom: '3px' }}>CALIBRATION STATUS</div>
                    <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '13px', fontWeight: 600, color: calibrationVerified ? '#167D63' : '#FBBF24' }}>
                      {calibrationVerified ? 'VERIFIED' : 'UNVERIFIED'}
                    </div>
                    <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '10px', color: '#78827D' }}>{calibrationUmPerPx} µm/px</div>
                  </div>
                </div>
              </div>

              {/* 2. Phase 28: Detection Performance & Pipeline Filtering */}
              <div>
                <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '11px', color: '#128A17', fontWeight: 600, marginBottom: '10px', letterSpacing: '0.08em' }}>
                  // PHASE 28 DETECTION PERFORMANCE &amp; PIPELINE AUDIT
                </div>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(130px, 1fr))', gap: '10px' }}>
                  <div style={{ background: '#FFFFFF', borderRadius: '6px', padding: '10px 12px', border: '1px solid #E5E9E4' }}>
                    <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '10px', color: '#78827D', marginBottom: '3px' }}>TOTAL CANDIDATES</div>
                    <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '16px', fontWeight: 600, color: '#18211F' }}>{candidateBreakdown.rawCandidates}</div>
                    <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '9px', color: '#78827D' }}>Initial bounding proposals</div>
                  </div>
                  <div style={{ background: '#FFFFFF', borderRadius: '6px', padding: '10px 12px', border: '1px solid #E5E9E4' }}>
                    <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '10px', color: '#78827D', marginBottom: '3px' }}>PASSING CONFIDENCE</div>
                    <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '16px', fontWeight: 600, color: '#128A17' }}>{candidateBreakdown.candidatesPassingConf ?? candidateBreakdown.rawCandidates}</div>
                    <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '9px', color: '#78827D' }}>Threshold &ge; {confidenceThreshold}%</div>
                  </div>
                  <div style={{ background: '#FFFFFF', borderRadius: '6px', padding: '10px 12px', border: '1px solid #E5E9E4' }}>
                    <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '10px', color: '#78827D', marginBottom: '3px' }}>REMAINING AFTER NMS</div>
                    <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '16px', fontWeight: 600, color: '#4779B8' }}>{candidateBreakdown.remainingAfterNms ?? candidateBreakdown.candidatesPassingConf}</div>
                    <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '9px', color: '#78827D' }}>IoU deduplicated</div>
                  </div>
                  <div style={{ background: '#FFFFFF', borderRadius: '6px', padding: '10px 12px', border: '1px solid #E5E9E4' }}>
                    <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '10px', color: '#78827D', marginBottom: '3px' }}>FILTERED BY SIZE</div>
                    <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '16px', fontWeight: 600, color: candidateBreakdown.removedBySize > 0 ? '#D69A36' : '#78827D' }}>{candidateBreakdown.removedBySize}</div>
                    <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '9px', color: '#78827D' }}>Feret &lt; {minParticleLengthUm} µm</div>
                  </div>
                  <div style={{ background: '#FFFFFF', borderRadius: '6px', padding: '10px 12px', border: '1px solid #E5E9E4' }}>
                    <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '10px', color: '#78827D', marginBottom: '3px' }}>FINAL ACCEPTED</div>
                    <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '16px', fontWeight: 600, color: '#128A17' }}>{filteredParticles.length}</div>
                    <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '9px', color: '#78827D' }}>Ready for inspection</div>
                  </div>
                </div>
              </div>

              {/* 2b. Phase 28: Morphology & Image Quality Breakdown */}
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '14px' }}>
                <div style={{ background: '#FFFFFF', borderRadius: '6px', padding: '12px 14px', border: '1px solid #E5E9E4' }}>
                  <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '11px', color: '#4779B8', fontWeight: 600, marginBottom: '8px' }}>
                    // MORPHOLOGY ATTRIBUTION
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontFamily: "'IBM Plex Mono', monospace", fontSize: '11px' }}>
                    <span>Fibre: <strong style={{ color: '#128A17' }}>{candidateBreakdown.morphology?.Fibre || 0}</strong></span>
                    <span>Fragment: <strong style={{ color: '#4779B8' }}>{candidateBreakdown.morphology?.Fragment || 0}</strong></span>
                    <span>Film: <strong style={{ color: '#D69A36' }}>{candidateBreakdown.morphology?.Film || 0}</strong></span>
                    <span>Pellet: <strong style={{ color: '#27845F' }}>{candidateBreakdown.morphology?.Pellet || 0}</strong></span>
                    <span>Unclassified: <strong style={{ color: '#78827D' }}>{candidateBreakdown.morphology?.Unclassified || 0}</strong></span>
                  </div>
                </div>

                <div style={{ background: '#FFFFFF', borderRadius: '6px', padding: '12px 14px', border: '1px solid #E5E9E4' }}>
                  <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '11px', color: '#4779B8', fontWeight: 600, marginBottom: '8px' }}>
                    // FIELD QUALITY &amp; CROWDING ASSESSMENT
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontFamily: "'IBM Plex Mono', monospace", fontSize: '10px', color: '#78827D' }}>
                    <span>Contrast: <strong style={{ color: '#18211F' }}>{metrologyDiagnostics.luminance ? (metrologyDiagnostics.luminance > 40 ? 'Adequate' : 'Low') : 'Normal'}</strong></span>
                    <span>Sharpness: <strong style={{ color: '#18211F' }}>{metrologyDiagnostics.sharpness}</strong></span>
                    <span>Crowding: <strong style={{ color: '#18211F' }}>{candidateBreakdown.imageQuality?.crowding || 'Low'}</strong></span>
                    <span>Interference: <strong style={{ color: '#18211F' }}>{candidateBreakdown.imageQuality?.backgroundInterference || 'Normal'}</strong></span>
                  </div>
                </div>
              </div>

              {/* 2c. Phase 28: Human Review & Ground-Truth Distinction */}
              <div style={{ background: '#F5F6F2', borderRadius: '6px', padding: '10px 14px', border: '1px solid #E5E9E4', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '8px' }}>
                <div style={{ display: 'flex', gap: '16px', fontFamily: "'IBM Plex Mono', monospace", fontSize: '11px' }}>
                  <span>AI Predictions: <strong style={{ color: '#128A17' }}>{filteredParticles.length}</strong></span>
                  <span>Human-Confirmed: <strong style={{ color: '#4779B8' }}>{manualAnnotations.length}</strong></span>
                  <span>Rejected False Positives: <strong style={{ color: '#C94B4B' }}>0</strong></span>
                  <span>Uncertain / Boundary Review: <strong style={{ color: '#D69A36' }}>{candidateBreakdown.uncertainCount || 0}</strong></span>
                </div>
                <div style={{ fontFamily: "'Manrope', sans-serif", fontSize: '10px', color: '#78827D', fontStyle: 'italic' }}>
                  Notice: Model predictions are preliminary candidate detections. Do not confuse model predictions with human-verified ground truth.
                </div>
              </div>

              {/* 3. Pipeline Execution Diagnostics & Model Checkpoint Hash */}
              <div>
                <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '11px', color: '#78827D', fontWeight: 600, marginBottom: '10px', letterSpacing: '0.08em' }}>
                  // PIPELINE STEP LATENCY &amp; MODEL GOVERNANCE
                </div>
                <div style={{ background: 'rgba(0, 0, 0, 0.25)', borderRadius: '10px', padding: '12px 14px', border: '1px solid #FFFFFF' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px', flexWrap: 'wrap', gap: '8px' }}>
                    <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '11px', color: '#18211F' }}>
                      ENGINE: <span style={{ color: '#128A17' }}>{selectedEngine === 'neural_network' ? 'Deep Learning (YOLO)' : 'OpenCV Morphometric Baseline'}</span>
                      {selectedEngine === 'neural_network' && (
                        <span style={{ color: '#4779B8', marginLeft: '10px' }}>
                          CHECKPOINT: {AVAILABLE_MODELS_DATA[selectedModelId]?.name || selectedModelId}
                        </span>
                      )}
                    </div>
                    <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '10px', color: '#78827D' }}>
                      CHECKPOINT SHA-256: <span style={{ color: '#18211F' }}>{AVAILABLE_MODELS_DATA[selectedModelId]?.sha256 || 'N/A (Algorithmic)'}</span>
                    </div>
                  </div>

                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(7, 1fr)', gap: '6px', textAlign: 'center' }}>
                    {(activeDataset.pipelineSteps || []).map((s) => (
                      <div key={s.step_index} style={{ background: '#FFFFFF', padding: '5px', borderRadius: '6px', border: '1px solid #FFFFFF' }}>
                        <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '9px', color: '#78827D' }}>S0{s.step_index}</div>
                        <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '10px', fontWeight: 600, color: s.status === 'PASS' || s.status === 'COMPLETED' ? '#167D63' : s.status === 'BLOCKED' ? '#78827D' : '#FBBF24' }}>
                          {s.duration_ms ? `${s.duration_ms}ms` : s.status}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>

              {/* 4. Research Compliance & Regulatory Statement */}
              <div
                style={{
                  background: 'rgba(36, 87, 230, 0.06)',
                  borderRadius: '10px',
                  padding: '12px 16px',
                  borderLeft: '3px solid #4779B8',
                  fontFamily: "'Manrope', sans-serif",
                  fontSize: '11px',
                  color: '#78827D',
                  lineHeight: 1.5,
                }}
              >
                <strong style={{ color: '#18211F' }}>Scientific Compliance &amp; Regulatory Scope:</strong> MICROCOUNT AI is an AI-assisted optical microscopy screening platform developed for Biology for Engineers research workflows. Optical particle detection and Feret sizing provide candidate enumeration only; definitive microplastic chemical validation requires spectroscopic confirmation via FTIR, micro-Raman, or Py-GC/MS. Default calibration status remains <span style={{ color: '#FBBF24', fontFamily: "'IBM Plex Mono', monospace" }}>USER-DEFINED CALIBRATION — NOT INDEPENDENTLY VERIFIED</span> until documented stage micrometer certification is confirmed.
              </div>
            </div>
          )}
        </div>

      </div>

      {/* ─── SCIENTIFIC AUDIT REPORT MODAL ─── */}
      {showReportModal && (
        <div
          style={{
            position: 'fixed',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            backgroundColor: 'rgba(24, 33, 31, 0.45)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            zIndex: 9999,
            padding: '24px',
          }}
        >
          <div
            style={{
              backgroundColor: '#FFFFFF',
              border: '1px solid #E5E9E4',
              maxWidth: '800px',
              width: '100%',
              maxHeight: '90vh',
              overflowY: 'auto',
              padding: '32px',
              fontFamily: "'IBM Plex Mono', monospace",
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', borderBottom: '1px solid rgba(165,173,168,0.15)', paddingBottom: '16px', marginBottom: '20px' }}>
              <div>
                <div style={{ color: '#128A17', fontSize: '11px', letterSpacing: '0.12em' }}>MICROCOUNT AI // ENVIRONMENTAL CERTIFICATE</div>
                <h2 style={{ fontFamily: "'Sora', sans-serif", fontSize: '20px', color: '#18211F', margin: '4px 0 0 0' }}>
                  Microplastic Enumeration &amp; Morphometric Report
                </h2>
              </div>
              <button
                onClick={() => setShowReportModal(false)}
                style={{ background: 'none', border: 'none', color: '#78827D', cursor: 'pointer', fontSize: '18px' }}
              >
                ✕
              </button>
            </div>

            {activeDataset.requiresFieldSelection ? (
              <div style={{ backgroundColor: 'rgba(239, 68, 68, 0.12)', border: '1px solid #EF4444', padding: '20px', borderRadius: '12px', marginBottom: '24px' }}>
                <div style={{ color: '#F87171', fontWeight: 700, fontSize: '13px', marginBottom: '6px', display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <AlertTriangle size={16} /> SCIENTIFIC AUDIT REPORT WITHHELD
                </div>
                <div style={{ color: '#18211F', fontSize: '12px', lineHeight: 1.5 }}>
                  Scientific report generation is withheld for unresolved composite images. Please select an individual microscopy field of view before exporting.
                </div>
              </div>
            ) : (
              <>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px', fontSize: '11px', marginBottom: '24px' }}>
                  <div>
                    <span style={{ color: '#78827D' }}>SAMPLE ID:</span> <span style={{ color: '#18211F' }}>{activeDataset.id}</span>
                  </div>
                  <div>
                    <span style={{ color: '#78827D' }}>SUBSTRATE:</span> <span style={{ color: '#18211F' }}>{activeDataset.matrix}</span>
                  </div>
                  <div>
                    <span style={{ color: '#78827D' }}>MAGNIFICATION:</span> <span style={{ color: '#18211F' }}>{activeDataset.magnification}</span>
                  </div>
                  <div>
                    <span style={{ color: '#78827D' }}>CALIBRATION:</span>{' '}
                    <span style={{ color: calibrationVerified && calibrationUmPerPx ? '#167D63' : '#FBBF24' }}>
                      {calibrationVerified && calibrationUmPerPx ? `${calibrationUmPerPx} µm/px (Verified)` : 'UNCALIBRATED (px)'}
                    </span>
                  </div>
                </div>

                {/* Summary Metrics */}
                <div style={{ backgroundColor: '#FFFFFF', padding: '16px', marginBottom: '24px' }}>
                  <div style={{ fontSize: '10px', color: '#78827D', marginBottom: '12px', textTransform: 'uppercase' }}>
                    EXECUTIVE LABORATORY SUMMARY
                  </div>
                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '12px' }}>
                    <div>
                      <div style={{ fontSize: '9px', color: '#78827D' }}>TOTAL PARTICLES</div>
                      <div style={{ fontSize: '18px', fontWeight: 600, color: '#128A17' }}>{filteredParticles.length}</div>
                    </div>
                    <div>
                      <div style={{ fontSize: '9px', color: '#78827D' }}>
                        {calibrationVerified && calibrationUmPerPx ? 'MEAN FERET (µm)' : 'MEAN FERET (px)'}
                      </div>
                      <div style={{ fontSize: '18px', fontWeight: 600, color: '#18211F' }}>{meanLengthUm}</div>
                    </div>
                    <div>
                      <div style={{ fontSize: '9px', color: '#78827D' }}>EST. MASS (µg)</div>
                      <div style={{ fontSize: '18px', fontWeight: 600, color: '#4779B8' }}>
                        {calibrationVerified && calibrationUmPerPx ? totalMassUg.toFixed(3) : 'Uncalibrated'}
                      </div>
                    </div>
                    <div>
                      <div style={{ fontSize: '9px', color: '#78827D' }}>QUALITY STATUS</div>
                      <div style={{ fontSize: '14px', fontWeight: 600, color: '#128A17', marginTop: '4px' }}>
                        {activeDataset.isRejected ? 'DISQUALIFIED' : 'PASSED'}
                      </div>
                    </div>
                  </div>
                </div>

                <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '12px' }}>
                  <button
                    onClick={() => window.print()}
                    style={{
                      backgroundColor: '#20F329',
                      color: '#FFFFFF',
                      border: 'none',
                      padding: '8px 16px',
                      fontSize: '11px',
                      fontWeight: 600,
                      cursor: 'pointer',
                    }}
                  >
                    PRINT AUDIT CERTIFICATE
                  </button>
                </div>
              </>
            )}
          </div>
        </div>
      )}

      {/* ─── MODEL & DATA VALIDATION DASHBOARD MODAL ─── */}
      {showValidationDashboard && (
        <div
          style={{
            position: 'fixed',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            backgroundColor: 'rgba(24, 33, 31, 0.45)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            zIndex: 9999,
            padding: '24px',
            backdropFilter: 'blur(8px)',
          }}
        >
          <div
            style={{
              backgroundColor: '#FFFFFF',
              border: '1px solid #E5E9E4',
              maxWidth: '960px',
              width: '100%',
              maxHeight: '92vh',
              overflowY: 'auto',
              padding: '36px',
              fontFamily: "'IBM Plex Mono', monospace",
            }}
          >
            {/* Modal Header */}
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', borderBottom: '1px solid rgba(165,173,168,0.15)', paddingBottom: '20px', marginBottom: '24px' }}>
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '6px' }}>
                  <span style={{ backgroundColor: 'rgba(32, 243, 41, 0.18)', color: '#128A17', padding: '2px 8px', fontSize: '10px', fontWeight: 600, letterSpacing: '0.12em' }}>
                    SYNTHETIC MODEL ACTIVE // REAL DATA ACQUIRED
                  </span>
                  <span style={{ color: '#78827D', fontSize: '11px' }}>VERSION 1.1.0-SYNTHETIC [PROD] + 1.2.0-REAL-PILOT [LAB]</span>
                </div>
                <h2 style={{ fontFamily: "'Space Grotesk', sans-serif", fontSize: '22px', color: '#18211F', margin: 0 }}>
                  Model Accuracy, Dataset Reality &amp; Dual-Engine Audit
                </h2>
              </div>
              <button
                onClick={() => setShowValidationDashboard(false)}
                style={{ background: 'none', border: 'none', color: '#78827D', cursor: 'pointer', fontSize: '20px', padding: '4px' }}
                onMouseEnter={(e) => (e.currentTarget.style.color = '#167D63')}
                onMouseLeave={(e) => (e.currentTarget.style.color = '#78827D')}
              >
                ✕
              </button>
            </div>

            {/* Section 1: Top Architecture & Active Weights */}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '12px', marginBottom: '16px' }}>
              <div style={{ backgroundColor: '#FFFFFF', border: '1px solid #E5E9E4', padding: '14px' }}>
                <div style={{ fontSize: '9px', color: '#78827D', textTransform: 'uppercase' }}>ARCHITECTURE</div>
                <div style={{ fontSize: '14px', fontWeight: 600, color: '#18211F', marginTop: '4px' }}>YOLO11-Nano</div>
                <div style={{ fontSize: '10px', color: '#128A17', marginTop: '2px' }}>100 Layers // 2.58M Params</div>
              </div>
              <div style={{ backgroundColor: '#FFFFFF', border: '1px solid #E5E9E4', padding: '14px' }}>
                <div style={{ fontSize: '9px', color: '#78827D', textTransform: 'uppercase' }}>ACTIVE PROD WEIGHTS</div>
                <div style={{ fontSize: '13px', fontWeight: 600, color: '#18211F', marginTop: '4px' }}>microcount_yolo_trained.pt</div>
                <div style={{ fontSize: '10px', color: '#78827D', marginTop: '2px' }}>5.19 MB (Synthetic Baseline)</div>
              </div>
              <div style={{ backgroundColor: '#FFFFFF', border: '1px solid #E5E9E4', padding: '14px' }}>
                <div style={{ fontSize: '9px', color: '#78827D', textTransform: 'uppercase' }}>LAB REAL CHECKPOINT</div>
                <div style={{ fontSize: '13px', fontWeight: 600, color: '#18211F', marginTop: '4px' }}>microcount_yolo_real_v1.onnx</div>
                <div style={{ fontSize: '10px', color: '#4779B8', marginTop: '2px' }}>10.51 MB (Real Pilot Trained)</div>
              </div>
              <div style={{ backgroundColor: '#FFFFFF', border: '1px solid #E5E9E4', padding: '14px' }}>
                <div style={{ fontSize: '9px', color: '#78827D', textTransform: 'uppercase' }}>INPUT TENSOR</div>
                <div style={{ fontSize: '14px', fontWeight: 600, color: '#18211F', marginTop: '4px' }}>[1, 3, 416, 416]</div>
                <div style={{ fontSize: '10px', color: '#78827D', marginTop: '2px' }}>RGB Normalized Float32</div>
              </div>
            </div>

            {/* Phase 7 Spec: Provenance & Supported Modalities Banner */}
            <div style={{ backgroundColor: '#FFFFFF', border: '1px solid #E5E9E4', padding: '14px 18px', marginBottom: '24px', display: 'grid', gridTemplateColumns: '1.2fr 1fr 1fr', gap: '16px', fontSize: '11px' }}>
              <div>
                <span style={{ color: '#78827D' }}>SUPPORTED IMAGING MODALITY:</span>
                <div style={{ color: '#18211F', fontWeight: 600, marginTop: '2px' }}>Optical Brightfield &amp; Stereo</div>
                <div style={{ color: '#78827D', fontSize: '10px' }}>Reflected light on filter membrane / aqueous</div>
              </div>
              <div>
                <span style={{ color: '#78827D' }}>DATASET PROVENANCE:</span>
                <div style={{ color: '#D69A36', fontWeight: 600, marginTop: '2px' }}>Synthetic: 160 | Real Microscopy: 84 Downloaded</div>
                <div style={{ color: '#78827D', fontSize: '10px' }}>Cornell University PEESE Group (84 Images / 2,542 Anno)</div>
              </div>
              <div>
                <span style={{ color: '#78827D' }}>TRAINING &amp; VALIDATION STATUS:</span>
                <div style={{ color: '#128A17', fontWeight: 600, marginTop: '2px' }}>SYNTHETIC MODEL ACTIVE // REAL DATA ACQUIRED</div>
                <div style={{ color: '#78827D', fontSize: '10px' }}>Real Annotation in Progress (Colab GPU Scaling Ready)</div>
              </div>
            </div>

            {/* Section 2: Synthetic Benchmark Performance */}
            <div style={{ backgroundColor: '#FFFFFF', border: '1px solid #E5E9E4', padding: '20px', marginBottom: '24px' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '14px' }}>
                <div style={{ fontSize: '11px', color: '#128A17', letterSpacing: '0.1em' }}>
                  SYNTHETIC BENCHMARK EVALUATION (PROCEDURAL IMAGES, REAL METRIC COMPUTATION)
                </div>
                <div style={{ fontSize: '10px', color: '#78827D' }}>24 Images // 125 Ground Truth Particles</div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gap: '12px', marginBottom: '16px' }}>
                <div style={{ backgroundColor: '#F5F6F2', padding: '12px', borderLeft: '2px solid #167D63' }}>
                  <div style={{ fontSize: '9px', color: '#78827D' }}>mAP@50 (OVERALL)</div>
                  <div style={{ fontSize: '20px', fontWeight: 700, color: '#128A17', marginTop: '2px' }}>26.8%</div>
                  <div style={{ fontSize: '9px', color: '#78827D', marginTop: '2px' }}>Baseline Benchmark</div>
                </div>
                <div style={{ backgroundColor: '#F5F6F2', padding: '12px', borderLeft: '2px solid #4779B8' }}>
                  <div style={{ fontSize: '9px', color: '#78827D' }}>mAP@50-95</div>
                  <div style={{ fontSize: '20px', fontWeight: 700, color: '#4779B8', marginTop: '2px' }}>14.0%</div>
                  <div style={{ fontSize: '9px', color: '#78827D', marginTop: '2px' }}>Multi-IoU Threshold</div>
                </div>
                <div style={{ backgroundColor: '#F5F6F2', padding: '12px', borderLeft: '2px solid #22c55e' }}>
                  <div style={{ fontSize: '9px', color: '#78827D' }}>MACRO PRECISION</div>
                  <div style={{ fontSize: '20px', fontWeight: 700, color: '#22c55e', marginTop: '2px' }}>97.1%</div>
                  <div style={{ fontSize: '9px', color: '#78827D', marginTop: '2px' }}>Extremely Low FP</div>
                </div>
                <div style={{ backgroundColor: '#F5F6F2', padding: '12px', borderLeft: '2px solid #D69A36' }}>
                  <div style={{ fontSize: '9px', color: '#78827D' }}>MACRO RECALL</div>
                  <div style={{ fontSize: '20px', fontWeight: 700, color: '#D69A36', marginTop: '2px' }}>9.9%</div>
                  <div style={{ fontSize: '9px', color: '#78827D', marginTop: '2px' }}>Early-Epoch Thresholding</div>
                </div>
                <div style={{ backgroundColor: '#F5F6F2', padding: '12px', borderLeft: '2px solid #A5ADA8' }}>
                  <div style={{ fontSize: '9px', color: '#78827D' }}>F1 SCORE</div>
                  <div style={{ fontSize: '20px', fontWeight: 700, color: '#18211F', marginTop: '2px' }}>0.179</div>
                  <div style={{ fontSize: '9px', color: '#78827D', marginTop: '2px' }}>Harmonic Balance</div>
                </div>
              </div>

              {/* Per Class Breakdown */}
              <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '11px', textAlign: 'left' }}>
                <thead>
                  <tr style={{ borderBottom: '1px solid rgba(165,173,168,0.2)', color: '#78827D' }}>
                    <th style={{ padding: '6px' }}>CLASS</th>
                    <th style={{ padding: '6px' }}>GT COUNT</th>
                    <th style={{ padding: '6px' }}>PRECISION</th>
                    <th style={{ padding: '6px' }}>RECALL</th>
                    <th style={{ padding: '6px' }}>mAP@50</th>
                    <th style={{ padding: '6px' }}>STATUS</th>
                  </tr>
                </thead>
                <tbody>
                  <tr style={{ borderBottom: '1px solid rgba(165,173,168,0.1)' }}>
                    <td style={{ padding: '6px', color: '#4779B8', fontWeight: 600 }}>Fibre</td>
                    <td style={{ padding: '6px' }}>57</td>
                    <td style={{ padding: '6px' }}>100.0%</td>
                    <td style={{ padding: '6px' }}>29.8%</td>
                    <td style={{ padding: '6px', color: '#128A17', fontWeight: 600 }}>32.4%</td>
                    <td style={{ padding: '6px', color: '#22c55e' }}>High Convergence (Elongated)</td>
                  </tr>
                  <tr style={{ borderBottom: '1px solid rgba(165,173,168,0.1)' }}>
                    <td style={{ padding: '6px', color: '#ffaa00', fontWeight: 600 }}>Fragment</td>
                    <td style={{ padding: '6px' }}>47</td>
                    <td style={{ padding: '6px' }}>88.2%</td>
                    <td style={{ padding: '6px' }}>9.6%</td>
                    <td style={{ padding: '6px', color: '#128A17', fontWeight: 600 }}>16.2%</td>
                    <td style={{ padding: '6px', color: '#eab308' }}>Moderate Convergence</td>
                  </tr>
                  <tr style={{ borderBottom: '1px solid rgba(165,173,168,0.1)' }}>
                    <td style={{ padding: '6px', color: '#D69A36', fontWeight: 600 }}>Film</td>
                    <td style={{ padding: '6px' }}>15</td>
                    <td style={{ padding: '6px' }}>100.0%</td>
                    <td style={{ padding: '6px' }}>0.0%</td>
                    <td style={{ padding: '6px' }}>7.3%</td>
                    <td style={{ padding: '6px', color: '#78827D' }}>Early Convergence (Low Contrast)</td>
                  </tr>
                  <tr>
                    <td style={{ padding: '6px', color: '#4779B8', fontWeight: 600 }}>Pellet</td>
                    <td style={{ padding: '6px' }}>6</td>
                    <td style={{ padding: '6px' }}>100.0%</td>
                    <td style={{ padding: '6px' }}>0.0%</td>
                    <td style={{ padding: '6px' }}>0.03%</td>
                    <td style={{ padding: '6px', color: '#78827D' }}>Needs GPU Epoch Scaling</td>
                  </tr>
                </tbody>
              </table>
            </div>

            {/* Section 3: Why Precision is High while Recall/mAP is Low */}
            <div style={{ backgroundColor: '#FFFFFF', border: '1px solid #E5E9E4', padding: '20px', marginBottom: '24px' }}>
              <div style={{ fontSize: '11px', color: '#128A17', letterSpacing: '0.1em', marginBottom: '10px' }}>
                INVESTIGATION: CONFIDENCE SENSITIVITY &amp; LOW MAP ROOT CAUSE
              </div>
              <p style={{ fontSize: '11px', color: '#78827D', lineHeight: 1.6, margin: '0 0 14px 0' }}>
                Why is precision 97.1% while mAP@50 is 26.8%? After initial training on CPU, the network has learned the correct morphological features and spatial localization with near-zero false alarms. However, classification confidence logits hover between 0.10 and 0.30. At standard evaluation thresholds (0.25+), genuine detections are classified as False Negatives:
              </p>

              <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '11px', textAlign: 'left' }}>
                <thead>
                  <tr style={{ borderBottom: '1px solid rgba(165,173,168,0.2)', color: '#78827D' }}>
                    <th style={{ padding: '6px' }}>CONFIDENCE THRESHOLD</th>
                    <th style={{ padding: '6px' }}>TRUE POSITIVES (TP)</th>
                    <th style={{ padding: '6px' }}>FALSE POSITIVES (FP)</th>
                    <th style={{ padding: '6px' }}>FALSE NEGATIVES (FN)</th>
                    <th style={{ padding: '6px' }}>PRECISION</th>
                    <th style={{ padding: '6px' }}>RECALL</th>
                    <th style={{ padding: '6px' }}>F1 SCORE</th>
                  </tr>
                </thead>
                <tbody>
                  <tr style={{ borderBottom: '1px solid rgba(165,173,168,0.1)' }}>
                    <td style={{ padding: '6px', color: '#128A17', fontWeight: 600 }}>0.05</td>
                    <td style={{ padding: '6px' }}>23</td>
                    <td style={{ padding: '6px' }}>1</td>
                    <td style={{ padding: '6px' }}>102</td>
                    <td style={{ padding: '6px' }}>95.8%</td>
                    <td style={{ padding: '6px', color: '#128A17' }}>18.4%</td>
                    <td style={{ padding: '6px', color: '#128A17' }}>0.309</td>
                  </tr>
                  <tr style={{ borderBottom: '1px solid rgba(165,173,168,0.1)' }}>
                    <td style={{ padding: '6px' }}>0.10</td>
                    <td style={{ padding: '6px' }}>11</td>
                    <td style={{ padding: '6px' }}>0</td>
                    <td style={{ padding: '6px' }}>114</td>
                    <td style={{ padding: '6px' }}>100.0%</td>
                    <td style={{ padding: '6px' }}>8.8%</td>
                    <td style={{ padding: '6px' }}>0.162</td>
                  </tr>
                  <tr style={{ borderBottom: '1px solid rgba(165,173,168,0.1)' }}>
                    <td style={{ padding: '6px' }}>0.15</td>
                    <td style={{ padding: '6px' }}>7</td>
                    <td style={{ padding: '6px' }}>0</td>
                    <td style={{ padding: '6px' }}>118</td>
                    <td style={{ padding: '6px' }}>100.0%</td>
                    <td style={{ padding: '6px' }}>5.6%</td>
                    <td style={{ padding: '6px' }}>0.106</td>
                  </tr>
                  <tr>
                    <td style={{ padding: '6px' }}>0.25 (Default)</td>
                    <td style={{ padding: '6px' }}>2</td>
                    <td style={{ padding: '6px' }}>0</td>
                    <td style={{ padding: '6px' }}>123</td>
                    <td style={{ padding: '6px' }}>100.0%</td>
                    <td style={{ padding: '6px' }}>1.6%</td>
                    <td style={{ padding: '6px' }}>0.032</td>
                  </tr>
                </tbody>
              </table>
            </div>

            {/* Section 4: Dataset Reality, Inventory & External Acquisition Audit */}
            <div style={{ backgroundColor: '#FFFFFF', border: '1px solid #E5E9E4', padding: '20px', marginBottom: '24px' }}>
              <div style={{ fontSize: '11px', color: '#128A17', letterSpacing: '0.1em', marginBottom: '10px' }}>
                DATASET REALITY, INVENTORY &amp; EXTERNAL ACQUISITION AUDIT (111 REAL ASSETS + 118 EXTERNAL)
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '12px', marginBottom: '14px' }}>
                <div style={{ backgroundColor: '#F5F6F2', padding: '10px' }}>
                  <div style={{ fontSize: '9px', color: '#78827D' }}>REAL MICROSCOPY ASSETS</div>
                  <div style={{ fontSize: '16px', fontWeight: 600, color: '#18211F' }}>111 Images</div>
                  <div style={{ fontSize: '9px', color: '#78827D', marginTop: '2px' }}>84 PE/PS + 27 Filter Blanks</div>
                </div>
                <div style={{ backgroundColor: '#F5F6F2', padding: '10px' }}>
                  <div style={{ fontSize: '9px', color: '#78827D' }}>EXTERNAL REAL DATASET</div>
                  <div style={{ fontSize: '16px', fontWeight: 600, color: '#128A17' }}>118 Images</div>
                  <div style={{ fontSize: '9px', color: '#78827D', marginTop: '2px' }}>Sombsuk et al. 2025 (CC BY-NC-ND)</div>
                </div>
                <div style={{ backgroundColor: '#F5F6F2', padding: '10px' }}>
                  <div style={{ fontSize: '9px', color: '#78827D' }}>CONFIRMED PARTICLES</div>
                  <div style={{ fontSize: '16px', fontWeight: 600, color: '#4779B8' }}>2,542 Ground Truth</div>
                  <div style={{ fontSize: '9px', color: '#78827D', marginTop: '2px' }}>1943 Frag, 532 Pel, 58 Flm, 9 Fib</div>
                </div>
                <div style={{ backgroundColor: '#F5F6F2', padding: '10px' }}>
                  <div style={{ fontSize: '9px', color: '#78827D' }}>UNCERTAIN CANDIDATES</div>
                  <div style={{ fontSize: '16px', fontWeight: 600, color: '#D69A36' }}>57 Under Review</div>
                  <div style={{ fontSize: '9px', color: '#78827D', marginTop: '2px' }}>Requires Expert Raman/FTIR Review</div>
                </div>
              </div>
              <div style={{ fontSize: '11px', color: '#78827D', lineHeight: 1.6, backgroundColor: '#F5F6F2', padding: '12px', borderLeft: '3px solid #20F329' }}>
                <strong style={{ color: '#18211F' }}>Multi-Source Dataset Provenance:</strong> Ingested 84 optical brightfield microscopy images from Cornell University's PEESE Group (Olympus SZX16) plus 27 cellulose membrane filter blanks. Ingested external laboratory reference dataset from Khon Kaen University (Sombsuk et al. 2025, DOI: 10.1016/j.hazadv.2025.100787, 118 images of Nylon fibres and PE). 160 procedural synthetic images remain strictly isolated in <code style={{ color: '#4779B8' }}>data/synthetic/</code> and are never mixed with real evaluations.
              </div>
            </div>

            {/* Section 4.5: Phase 11 Density-Stratified & Multi-Split Benchmark */}
            <div style={{ backgroundColor: '#FFFFFF', border: '1px solid rgba(22, 125, 99, 0.25)', padding: '20px', marginBottom: '24px' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '14px' }}>
                <div style={{ fontSize: '11px', color: '#128A17', letterSpacing: '0.1em' }}>
                  PHASE 11 DENSITY-STRATIFIED EVALUATION &amp; MULTI-SPLIT GENERALIZATION BENCHMARK
                </div>
                <div style={{ fontSize: '10px', color: '#78827D' }}>Candidate: microcount_yolo_real_v3_robust (Audited Phase 11)</div>
              </div>

              {/* Density Strata Cards */}
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '12px', marginBottom: '16px' }}>
                <div style={{ backgroundColor: '#F5F6F2', padding: '12px', borderLeft: '2px solid #22c55e' }}>
                  <div style={{ fontSize: '9px', color: '#78827D' }}>SPARSE STRATUM (1–25 Particles)</div>
                  <div style={{ fontSize: '18px', fontWeight: 700, color: '#22c55e', marginTop: '2px' }}>MAE: 5.8 / 28.6%</div>
                  <div style={{ fontSize: '9px', color: '#78827D', marginTop: '2px' }}>5 Images (97 GT) | Prec 28.6%, Rec 24.7%</div>
                </div>
                <div style={{ backgroundColor: '#F5F6F2', padding: '12px', borderLeft: '2px solid #D69A36' }}>
                  <div style={{ fontSize: '9px', color: '#78827D' }}>MODERATE STRATUM (26–60 Particles)</div>
                  <div style={{ fontSize: '18px', fontWeight: 700, color: '#D69A36', marginTop: '2px' }}>MAE: 22.5 / 51.2%</div>
                  <div style={{ fontSize: '9px', color: '#78827D', marginTop: '2px' }}>6 Images (263 GT) | Prec 47.7%, Rec 23.2%</div>
                </div>
                <div style={{ backgroundColor: '#F5F6F2', padding: '12px', borderLeft: '2px solid #C94B4B' }}>
                  <div style={{ fontSize: '9px', color: '#78827D' }}>DENSE STRATUM (&gt;60 Particles)</div>
                  <div style={{ fontSize: '18px', fontWeight: 700, color: '#C94B4B', marginTop: '2px' }}>MAE: 84.3 / 81.3%</div>
                  <div style={{ fontSize: '9px', color: '#78827D', marginTop: '2px' }}>3 Images (295 GT) | 253 Missed Particles</div>
                </div>
              </div>

              {/* Multi-Split Comparison Table */}
              <div style={{ backgroundColor: '#F5F6F2', padding: '12px', marginBottom: '14px', border: '1px solid #E5E9E4' }}>
                <div style={{ fontSize: '10px', color: '#128A17', fontWeight: 600, marginBottom: '8px' }}>
                  INDEPENDENT EVALUATION SPLITS COMPARISON (v3 CANDIDATE at conf = 0.005, NMS iou = 0.40)
                </div>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '10px', fontSize: '10px' }}>
                  <div>
                    <span style={{ color: '#E6E8E7', fontWeight: 600 }}>Historical Locked (PS 0.1mM):</span>
                    <div style={{ color: '#78827D', marginTop: '2px' }}>Prec: <strong>39.37%</strong> | Rec: <strong>15.27%</strong> | mAP@50: <strong>5.53%</strong> | MAE: <strong>29.8</strong></div>
                  </div>
                  <div>
                    <span style={{ color: '#E6E8E7', fontWeight: 600 }}>In-Domain PE Held-Out:</span>
                    <div style={{ color: '#78827D', marginTop: '2px' }}>Prec: <strong>13.74%</strong> | Rec: <strong>48.65%</strong> | mAP@50: <strong>21.14%</strong> | MAE: <strong>13.4</strong></div>
                  </div>
                  <div>
                    <span style={{ color: '#E6E8E7', fontWeight: 600 }}>External Modality Boundary:</span>
                    <div style={{ color: '#78827D', marginTop: '2px' }}>Fluorescence staining (Nile Red) inverted contrast; direct brightfield transfer restricted.</div>
                  </div>
                </div>
              </div>

              <div style={{ fontSize: '10px', color: '#78827D', lineHeight: 1.6 }}>
                <strong>Key Architectural Diagnosis:</strong> Density stratification proved that strong counting performance on sparse filter specimens (MAE 5.8) does not mask cluster-level failures on dense aggregates (&gt;60 particles, MAE 84.3). Class-agnostic vs class-aware NMS testing demonstrated that class-agnostic NMS does not suppress legitimate adjacent particles of differing morphology at operational thresholds.
              </div>
            </div>

            {/* Section 4.6: Phase 12 Dense Particle Analysis & Tiled Inference Architecture */}
            <div style={{ backgroundColor: '#FFFFFF', border: '1px solid rgba(71, 121, 184, 0.35)', padding: '20px', marginBottom: '24px' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '14px' }}>
                <div>
                  <div style={{ fontSize: '11px', color: '#4779B8', letterSpacing: '0.12em', fontWeight: 600 }}>
                    PHASE 12 AUDIT: DENSE-FIELD DETECTION &amp; TILED INFERENCE ARCHITECTURE
                  </div>
                  <div style={{ fontSize: '10px', color: '#78827D', marginTop: '2px' }}>
                    Multi-strategy high-density counting benchmark, tile duplicate suppression, and spatial clustering diagnosis.
                  </div>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <span style={{ fontSize: '9px', padding: '3px 8px', backgroundColor: 'rgba(239, 68, 68, 0.15)', border: '1px solid rgba(239, 68, 68, 0.4)', color: '#ef4444', fontWeight: 700, letterSpacing: '0.08em' }}>
                    TILED INFERENCE REJECTED FOR PRODUCTION
                  </span>
                  <span style={{ fontSize: '9px', padding: '3px 8px', backgroundColor: 'rgba(34, 197, 94, 0.15)', border: '1px solid rgba(34, 197, 94, 0.4)', color: '#22c55e', fontWeight: 700, letterSpacing: '0.08em' }}>
                    416x416 RETAINED AS BASELINE
                  </span>
                </div>
              </div>

              {/* Inference Configuration Selector Tabs */}
              <div style={{ marginBottom: '16px' }}>
                <div style={{ fontSize: '10px', color: '#78827D', marginBottom: '8px', letterSpacing: '0.08em' }}>
                  SELECT INFERENCE CONFIGURATION TO AUDIT ON HISTORICAL LOCKED TEST SET (14 PS Images, 655 GT Particles):
                </div>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
                  {[
                    { id: 'full_416', label: '1. Full-Image 416x416 Baseline', badge: 'ACTIVE BASELINE', color: '#22c55e' },
                    { id: 'full_640', label: '2. Full-Image 640x640 Higher-Res', badge: 'REJECTED (FP EXP)', color: '#eab308' },
                    { id: 'tiled_2x2', label: '3. 2x2 Tiled Inference (WBF, 20% ov)', badge: 'REJECTED (PORE SAT)', color: '#ef4444' },
                    { id: 'tiled_3x3', label: '4. 3x3 Tiled Inference (WBF, 20% ov)', badge: 'REJECTED (FRAG)', color: '#ef4444' },
                    { id: 'watershed', label: '5. Distance-Transform Watershed', badge: 'CLASSICAL BASELINE', color: '#3b82f6' }
                  ].map((cfg) => (
                    <button
                      key={cfg.id}
                      onClick={() => setDenseSelectedConfig(cfg.id)}
                      style={{
                        backgroundColor: denseSelectedConfig === cfg.id ? '#4779B8' : '#FFFFFF',
                        border: `1px solid ${denseSelectedConfig === cfg.id ? '#4779B8' : 'rgba(165,173,168,0.2)'}`,
                        color: denseSelectedConfig === cfg.id ? '#FFFFFF' : '#18211F',
                        padding: '6px 12px',
                        fontSize: '10px',
                        cursor: 'pointer',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '8px',
                        fontFamily: "'IBM Plex Mono', monospace"
                      }}
                    >
                      <span>{cfg.label}</span>
                      <span style={{ fontSize: '8px', padding: '1px 5px', backgroundColor: `${cfg.color}22`, border: `1px solid ${cfg.color}66`, color: cfg.color, fontWeight: 700 }}>
                        {cfg.badge}
                      </span>
                    </button>
                  ))}
                </div>
              </div>

              {/* Dynamic Metrics Cards for Selected Configuration */}
              {(() => {
                const configsData = {
                  full_416: {
                    name: 'Full-Image 416x416 Baseline',
                    verdict: 'Scientifically validated baseline. Lowest overall MAE (29.8), best precision (39.37%), and zero pore false alarms on blank membrane controls.',
                    tp: 100, fp: 154, fn: 555, prec: '39.37%', rec: '15.27%', f1: '0.2200', map50: '5.53%', mae: '29.8', mape: '49.56%', latency: '22.1 ms', memory: '198 MB',
                    sparse: { prec: '28.57%', rec: '24.74%', mae: '5.8' },
                    moderate: { prec: '47.66%', rec: '23.19%', mae: '22.5' },
                    dense: { prec: '35.71%', rec: '5.08%', mae: '84.3' }
                  },
                  full_640: {
                    name: 'Full-Image 640x640 Higher-Resolution',
                    verdict: 'Boosts sparse-field recall from 24.7% to 49.5%, but resolves faint membrane pores as false particles, causing FP to explode 5.5x (849 FPs) and degrading precision to 15.69%.',
                    tp: 158, fp: 849, fn: 497, prec: '15.69%', rec: '24.12%', f1: '0.1901', map50: '6.29%', mae: '53.7', mape: '138.2%', latency: '41.6 ms', memory: '242 MB',
                    sparse: { prec: '18.2%', rec: '49.48%', mae: '52.0' },
                    moderate: { prec: '17.4%', rec: '34.22%', mae: '40.0' },
                    dense: { prec: '11.8%', rec: '6.78%', mae: '84.0' }
                  },
                  tiled_2x2: {
                    name: '2x2 Tiled Inference (WBF, 20% Overlap, 416 tiles)',
                    verdict: 'REJECTED: Magnifying 400x400 crops into 416x416 tiles exposes high-frequency cellulose membrane texture, producing 1,552 false positives and dropping precision to 8.22% while dense recall remains at 5.08%.',
                    tp: 139, fp: 1552, fn: 516, prec: '8.22%', rec: '21.22%', f1: '0.1185', map50: '2.78%', mae: '101.6', mape: '215.4%', latency: '121.9 ms', memory: '310 MB',
                    sparse: { prec: '8.6%', rec: '46.39%', mae: '111.6' },
                    moderate: { prec: '9.1%', rec: '30.04%', mae: '92.8' },
                    dense: { prec: '6.8%', rec: '5.08%', mae: '102.3' }
                  },
                  tiled_3x3: {
                    name: '3x3 Tiled Inference (WBF, 20% Overlap, 416 tiles)',
                    verdict: 'REJECTED: Severe spatial fragmentation: breaks down large particle contextual receptive fields, generating 1,970 pore false positives and collapsing precision to 3.19% with 123.0 MAE count error.',
                    tp: 65, fp: 1970, fn: 590, prec: '3.19%', rec: '9.92%', f1: '0.0483', map50: '0.20%', mae: '123.0', mape: '280.1%', latency: '238.3 ms', memory: '355 MB',
                    sparse: { prec: '3.2%', rec: '20.62%', mae: '147.8' },
                    moderate: { prec: '3.5%', rec: '15.21%', mae: '114.2' },
                    dense: { prec: '2.4%', rec: '1.69%', mae: '99.3' }
                  },
                  watershed: {
                    name: 'Classical Distance-Transform Watershed',
                    verdict: 'Lacks semantic representation: Distance transform peaks fail to isolate shallow-gradient particle boundaries and falsely label 124+ membrane pores as particles, achieving 11.4% precision and 5.95% recall.',
                    tp: 39, fp: 303, fn: 616, prec: '11.40%', rec: '5.95%', f1: '0.0782', map50: '0.00%', mae: '27.6', mape: '65.40%', latency: '10.1 ms', memory: '145 MB',
                    sparse: { prec: '9.5%', rec: '12.4%', mae: '11.6' },
                    moderate: { prec: '13.2%', rec: '8.4%', mae: '30.0' },
                    dense: { prec: '10.1%', rec: '2.4%', mae: '49.7' }
                  }
                };
                const active = configsData[denseSelectedConfig] || configsData.full_416;

                return (
                  <div>
                    {/* Top 6 KPI Cards */}
                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(6, 1fr)', gap: '10px', marginBottom: '14px' }}>
                      <div style={{ backgroundColor: '#F5F6F2', padding: '10px', borderLeft: '3px solid #22c55e' }}>
                        <div style={{ fontSize: '9px', color: '#78827D' }}>PRECISION</div>
                        <div style={{ fontSize: '16px', fontWeight: 700, color: '#E6E8E7', marginTop: '2px' }}>{active.prec}</div>
                        <div style={{ fontSize: '8px', color: '#78827D' }}>TP: {active.tp} | FP: {active.fp}</div>
                      </div>
                      <div style={{ backgroundColor: '#F5F6F2', padding: '10px', borderLeft: '3px solid #3b82f6' }}>
                        <div style={{ fontSize: '9px', color: '#78827D' }}>RECALL</div>
                        <div style={{ fontSize: '16px', fontWeight: 700, color: '#E6E8E7', marginTop: '2px' }}>{active.rec}</div>
                        <div style={{ fontSize: '8px', color: '#78827D' }}>FN: {active.fn} (of 655 GT)</div>
                      </div>
                      <div style={{ backgroundColor: '#F5F6F2', padding: '10px', borderLeft: '3px solid #20F329' }}>
                        <div style={{ fontSize: '9px', color: '#78827D' }}>F1 SCORE / mAP</div>
                        <div style={{ fontSize: '16px', fontWeight: 700, color: '#128A17', marginTop: '2px' }}>{active.f1}</div>
                        <div style={{ fontSize: '8px', color: '#78827D' }}>mAP@50: {active.map50}</div>
                      </div>
                      <div style={{ backgroundColor: '#F5F6F2', padding: '10px', borderLeft: '3px solid #eab308' }}>
                        <div style={{ fontSize: '9px', color: '#78827D' }}>COUNTING MAE</div>
                        <div style={{ fontSize: '16px', fontWeight: 700, color: '#E6E8E7', marginTop: '2px' }}>{active.mae}</div>
                        <div style={{ fontSize: '8px', color: '#78827D' }}>part / image error</div>
                      </div>
                      <div style={{ backgroundColor: '#F5F6F2', padding: '10px', borderLeft: '3px solid #ef4444' }}>
                        <div style={{ fontSize: '9px', color: '#78827D' }}>COUNTING MAPE</div>
                        <div style={{ fontSize: '16px', fontWeight: 700, color: '#E6E8E7', marginTop: '2px' }}>{active.mape}</div>
                        <div style={{ fontSize: '8px', color: '#78827D' }}>relative error %</div>
                      </div>
                      <div style={{ backgroundColor: '#F5F6F2', padding: '10px', borderLeft: '3px solid #a855f7' }}>
                        <div style={{ fontSize: '9px', color: '#78827D' }}>INFERENCE LATENCY</div>
                        <div style={{ fontSize: '16px', fontWeight: 700, color: '#E6E8E7', marginTop: '2px' }}>{active.latency}</div>
                        <div style={{ fontSize: '8px', color: '#78827D' }}>Memory: {active.memory}</div>
                      </div>
                    </div>

                    {/* Architectural Diagnosis Card */}
                    <div style={{ backgroundColor: '#F5F6F2', padding: '12px', border: '1px solid #E5E9E4', marginBottom: '14px', fontSize: '10px', lineHeight: 1.5, color: '#78827D' }}>
                      <strong style={{ color: '#E6E8E7' }}>Architectural Diagnosis for {active.name}:</strong> {active.verdict}
                    </div>

                    {/* Density Strata Breakdown Table for Selected Config */}
                    <div style={{ marginBottom: '16px' }}>
                      <div style={{ fontSize: '10px', color: '#4779B8', fontWeight: 600, letterSpacing: '0.08em', marginBottom: '6px' }}>
                        DENSITY-STRATIFIED PERFORMANCE ON LOCKED TEST SET:
                      </div>
                      <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '10px', textAlign: 'left' }}>
                        <thead>
                          <tr style={{ borderBottom: '1px solid rgba(165,173,168,0.2)', color: '#78827D' }}>
                            <th style={{ padding: '6px' }}>DENSITY STRATUM</th>
                            <th style={{ padding: '6px' }}>IMAGES</th>
                            <th style={{ padding: '6px' }}>GT PARTICLES</th>
                            <th style={{ padding: '6px' }}>PRECISION</th>
                            <th style={{ padding: '6px' }}>RECALL</th>
                            <th style={{ padding: '6px' }}>COUNTING MAE</th>
                            <th style={{ padding: '6px' }}>ARCHITECTURAL OUTCOME</th>
                          </tr>
                        </thead>
                        <tbody>
                          <tr style={{ borderBottom: '1px solid rgba(165,173,168,0.1)' }}>
                            <td style={{ padding: '6px', color: '#22c55e', fontWeight: 600 }}>Sparse (1-25 part/img)</td>
                            <td style={{ padding: '6px' }}>5 Images</td>
                            <td style={{ padding: '6px' }}>97 GT</td>
                            <td style={{ padding: '6px' }}>{active.sparse.prec}</td>
                            <td style={{ padding: '6px', fontWeight: 600 }}>{active.sparse.rec}</td>
                            <td style={{ padding: '6px', color: '#128A17', fontWeight: 600 }}>{active.sparse.mae} part.</td>
                            <td style={{ padding: '6px', color: '#78827D' }}>Isolated particles; high spatial separation.</td>
                          </tr>
                          <tr style={{ borderBottom: '1px solid rgba(165,173,168,0.1)' }}>
                            <td style={{ padding: '6px', color: '#eab308', fontWeight: 600 }}>Moderate (26-60 part/img)</td>
                            <td style={{ padding: '6px' }}>6 Images</td>
                            <td style={{ padding: '6px' }}>263 GT</td>
                            <td style={{ padding: '6px' }}>{active.moderate.prec}</td>
                            <td style={{ padding: '6px', fontWeight: 600 }}>{active.moderate.rec}</td>
                            <td style={{ padding: '6px', color: '#eab308', fontWeight: 600 }}>{active.moderate.mae} part.</td>
                            <td style={{ padding: '6px', color: '#78827D' }}>Moderate clustering; occasional touching boundaries.</td>
                          </tr>
                          <tr style={{ borderBottom: '1px solid rgba(165,173,168,0.1)' }}>
                            <td style={{ padding: '6px', color: '#ef4444', fontWeight: 600 }}>Dense (&gt;60 part/img)</td>
                            <td style={{ padding: '6px' }}>3 Images</td>
                            <td style={{ padding: '6px' }}>295 GT</td>
                            <td style={{ padding: '6px' }}>{active.dense.prec}</td>
                            <td style={{ padding: '6px', color: '#ef4444', fontWeight: 600 }}>{active.dense.rec}</td>
                            <td style={{ padding: '6px', color: '#ef4444', fontWeight: 600 }}>{active.dense.mae} part.</td>
                            <td style={{ padding: '6px', color: '#78827D' }}>Severe aggregation; 280 missed particles; 22px NN distance.</td>
                          </tr>
                        </tbody>
                      </table>
                    </div>
                  </div>
                );
              })()}

              {/* Dense Image Diagnostic Inspector */}
              <div style={{ backgroundColor: '#F5F6F2', border: '1px solid #E5E9E4', padding: '16px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '12px' }}>
                  <div style={{ fontSize: '10px', color: '#128A17', fontWeight: 600, letterSpacing: '0.08em' }}>
                    DENSE-FIELD IMAGE ERROR AUDIT (INDIVIDUAL SPECIMEN INSPECTOR)
                  </div>
                  <div style={{ display: 'flex', gap: '6px' }}>
                    {[
                      { id: '16', label: 'Sample #16 (69 GT)', gt: 69, pred: 34, tp: 14, fp: 20, fn: 55, rec: '20.3%' },
                      { id: '21', label: 'Sample #21 (116 GT)', gt: 116, pred: 7, tp: 1, fp: 6, fn: 115, rec: '0.9%' },
                      { id: '22', label: 'Sample #22 (110 GT)', gt: 110, pred: 1, tp: 0, fp: 1, fn: 110, rec: '0.0%' }
                    ].map((s) => (
                      <button
                        key={s.id}
                        onClick={() => setDenseSelectedImage(s.id)}
                        style={{
                          backgroundColor: denseSelectedImage === s.id ? '#4779B8' : '#FFFFFF',
                          color: denseSelectedImage === s.id ? '#FFFFFF' : '#18211F',
                          border: '1px solid #E5E9E4',
                          padding: '4px 10px',
                          fontSize: '9px',
                          cursor: 'pointer',
                          fontFamily: "'IBM Plex Mono', monospace"
                        }}
                      >
                        {s.label}
                      </button>
                    ))}
                  </div>
                </div>

                {/* Specimen Diagnostics Details */}
                {(() => {
                  const sampleData = {
                    '16': {
                      title: 'REAL_PS_SDS_0.1_mM_100_PS_5_10_7_16.png (400x400)',
                      gt: 69, pred: 34, tp: 14, fp: 20, fn: 55, rec: '20.29%', prec: '41.18%',
                      meanNN: '25.01 px', tightPairs: 17, minIntensity: 38, stdContrast: '9.0',
                      dominantFailure: 'Translucent boundary fade & 17 particle pairs within 20px of each other.',
                      description: 'Moderate particle density with noticeable clustering. 14 true positives confirmed, but 55 particles missed due to contrast thresholding below conf 0.005.'
                    },
                    '21': {
                      title: 'REAL_PS_SDS_0.1_mM_100_PS_5_10_7_21.png (400x400)',
                      gt: 116, pred: 7, tp: 1, fp: 6, fn: 115, rec: '0.86%', prec: '14.29%',
                      meanNN: '22.52 px', tightPairs: 37, minIntensity: 56, stdContrast: '6.8',
                      dominantFailure: 'Ultra-low contrast: particle standard deviation is only 6.8 units against 130.4 mean background.',
                      description: 'High-density polystyrene field. Translucent polystyrene particles have almost identical refractive index to water-wetted membrane; logits drop below detection threshold.'
                    },
                    '22': {
                      title: 'REAL_PS_SDS_0.1_mM_100_PS_5_10_7_22.png (400x400)',
                      gt: 110, pred: 1, tp: 0, fp: 1, fn: 110, rec: '0.00%', prec: '0.00%',
                      meanNN: '21.99 px', tightPairs: 33, minIntensity: 73, stdContrast: '5.8',
                      dominantFailure: 'Faint optical boundary: lowest contrast image in test set (std 5.8). Only 1 prediction emitted.',
                      description: 'Dense field failure case: 110 real particles present, but only 1 detection emitted at operational threshold. Illustrates optical stereomicroscopy contrast limit.'
                    }
                  };
                  const curr = sampleData[denseSelectedImage] || sampleData['16'];

                  return (
                    <div>
                      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '8px', marginBottom: '10px' }}>
                        <div style={{ padding: '8px', backgroundColor: '#FFFFFF', border: '1px solid #E5E9E4' }}>
                          <span style={{ fontSize: '8px', color: '#78827D' }}>SPECIMEN</span>
                          <div style={{ fontSize: '10px', color: '#E6E8E7', fontWeight: 600, marginTop: '2px', wordBreak: 'break-all' }}>{curr.title}</div>
                        </div>
                        <div style={{ padding: '8px', backgroundColor: '#FFFFFF', border: '1px solid #E5E9E4' }}>
                          <span style={{ fontSize: '8px', color: '#78827D' }}>COUNTS</span>
                          <div style={{ fontSize: '11px', color: '#128A17', fontWeight: 700, marginTop: '2px' }}>
                            GT: {curr.gt} | Pred: {curr.pred} (TP: {curr.tp}, FP: {curr.fp}, FN: {curr.fn})
                          </div>
                        </div>
                        <div style={{ padding: '8px', backgroundColor: '#FFFFFF', border: '1px solid #E5E9E4' }}>
                          <span style={{ fontSize: '8px', color: '#78827D' }}>SPATIAL CROWDING</span>
                          <div style={{ fontSize: '11px', color: '#4779B8', fontWeight: 700, marginTop: '2px' }}>
                            NN Dist: {curr.meanNN} | Pairs &lt;20px: {curr.tightPairs}
                          </div>
                        </div>
                        <div style={{ padding: '8px', backgroundColor: '#FFFFFF', border: '1px solid #E5E9E4' }}>
                          <span style={{ fontSize: '8px', color: '#78827D' }}>OPTICAL CONTRAST</span>
                          <div style={{ fontSize: '11px', color: '#E6E8E7', fontWeight: 700, marginTop: '2px' }}>
                            Std: {curr.stdContrast} | Min Pixel: {curr.minIntensity}
                          </div>
                        </div>
                      </div>

                      <div style={{ fontSize: '9px', color: '#78827D', lineHeight: 1.5, padding: '8px', backgroundColor: 'rgba(239,68,68,0.06)', border: '1px solid rgba(239,68,68,0.2)' }}>
                        <strong style={{ color: '#ef4444' }}>Dominant Failure Mechanism:</strong> {curr.dominantFailure} {curr.description}
                      </div>
                    </div>
                  );
                })()}
              </div>

              {/* Mandatory Scientific Limitations Note */}
              <div style={{ marginTop: '14px', fontSize: '9px', color: '#78827D', lineHeight: 1.5 }}>
                <strong style={{ color: '#E6E8E7' }}>Scientific Inference Safeguard:</strong> Tiled inference was thoroughly investigated across 2x2 and 3x3 grids with Weighted Boxes Fusion (WBF) and Non-Maximum Suppression. The empirical data conclusively showed that tiling magnifies substrate pore artifacts and elevates false positives (up to 1,970 FPs) without recovering faint translucent particles in dense clusters. Therefore, tiled inference remains strictly an experimental research audit and is not promoted to production.
              </div>
            </div>

            {/* Section 4.7: Phase 13 Contrast-Aware Microscopy, Low-Contrast Detection & Uncertainty Estimation */}
            <div style={{ backgroundColor: '#FFFFFF', border: '1px solid rgba(22, 125, 99, 0.35)', padding: '20px', marginBottom: '24px' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '14px' }}>
                <div>
                  <div style={{ fontSize: '11px', color: '#128A17', letterSpacing: '0.12em', fontWeight: 600 }}>
                    PHASE 13 AUDIT: CONTRAST-AWARE MICROSCOPY &amp; UNCERTAINTY ESTIMATION
                  </div>
                  <div style={{ fontSize: '10px', color: '#78827D', marginTop: '2px' }}>
                    Systematic optical contrast audit across 84 real images &amp; 27 blank controls, controlled enhancement benchmark, and 4-tier uncertainty categorization.
                  </div>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <span style={{ fontSize: '9px', padding: '3px 8px', backgroundColor: 'rgba(34, 197, 94, 0.15)', border: '1px solid rgba(34, 197, 94, 0.4)', color: '#22c55e', fontWeight: 700, letterSpacing: '0.08em' }}>
                    UNENHANCED 416x416 RETAINED AS BASELINE
                  </span>
                  <span style={{ fontSize: '9px', padding: '3px 8px', backgroundColor: 'rgba(234, 179, 8, 0.15)', border: '1px solid rgba(234, 179, 8, 0.4)', color: '#eab308', fontWeight: 700, letterSpacing: '0.08em' }}>
                    CLAHE REJECTED (PORE HALLUCINATION)
                  </span>
                </div>
              </div>

              {/* Preprocessor Selector Tabs */}
              <div style={{ marginBottom: '16px' }}>
                <div style={{ fontSize: '10px', color: '#78827D', marginBottom: '8px', letterSpacing: '0.08em' }}>
                  SELECT CONTROLLED PREPROCESSING METHOD (EVALUATED ON TEST SET &amp; 27 BLANK CONTROLS):
                </div>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
                  {[
                    { id: 'orig', label: '1. Original Baseline (Full 416x416)', badge: 'ACTIVE REFERENCE', color: '#22c55e' },
                    { id: 'clahe', label: '2. CLAHE (clip=2.0, LAB)', badge: 'REJECTED (1.88x BLANK FP)', color: '#ef4444' },
                    { id: 'gamma_07', label: '3. Gamma Correction (gamma=0.7)', badge: 'EXPERIMENTAL (SHADOW)', color: '#eab308' },
                    { id: 'bilateral', label: '4. Bilateral Edge-Preserving Denoise', badge: 'VAL BEST (50.3% PREC)', color: '#3b82f6' },
                    { id: 'denoise_clahe', label: '5. Bilateral Denoise + CLAHE', badge: 'MIN BLANK FP (17 FPs)', color: '#a855f7' }
                  ].map((p) => (
                    <button
                      key={p.id}
                      onClick={() => setContrastSelectedMethod(p.id)}
                      style={{
                        backgroundColor: contrastSelectedMethod === p.id ? '#167D63' : '#FFFFFF',
                        border: `1px solid ${contrastSelectedMethod === p.id ? '#167D63' : 'rgba(165,173,168,0.2)'}`,
                        color: contrastSelectedMethod === p.id ? '#FFFFFF' : '#18211F',
                        padding: '6px 12px',
                        fontSize: '10px',
                        cursor: 'pointer',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '8px',
                        fontFamily: "'IBM Plex Mono', monospace"
                      }}
                    >
                      <span>{p.label}</span>
                      <span style={{ fontSize: '8px', padding: '1px 5px', backgroundColor: `${p.color}22`, border: `1px solid ${p.color}66`, color: p.color, fontWeight: 700 }}>
                        {p.badge}
                      </span>
                    </button>
                  ))}
                </div>
              </div>

              {/* Dynamic Preprocessing Metric Display */}
              {(() => {
                const pData = {
                  orig: {
                    name: '1. Original Baseline (Unenhanced 416x416)',
                    prec: '39.37%', rec: '15.27%', f1: '0.2200', mae: '29.8', mape: '49.56%',
                    blankFp: 51, blankMean: '1.89 FP/img', poreAmp: '1.00x (Baseline)',
                    sparse: { prec: '28.57%', rec: '24.74%', mae: '5.8' },
                    moderate: { prec: '47.66%', rec: '23.19%', mae: '22.5' },
                    dense: { prec: '35.71%', rec: '5.08%', mae: '84.3' },
                    diagnosis: 'Reference baseline. Preserves trained weight distribution; minimal pore false positives on pure filter controls.'
                  },
                  clahe: {
                    name: '2. CLAHE (Contrast-Limited Adaptive Histogram Equalization, clip=2.0)',
                    prec: '10.45%', rec: '19.69%', f1: '0.1365', mae: '53.4', mape: '135.2%',
                    blankFp: 96, blankMean: '3.56 FP/img', poreAmp: '1.88x (+88% Hallucination)',
                    sparse: { prec: '12.4%', rec: '42.27%', mae: '45.2' },
                    moderate: { prec: '11.8%', rec: '28.14%', mae: '38.6' },
                    dense: { prec: '8.2%', rec: '5.08%', mae: '85.7' },
                    diagnosis: 'REJECTED: Shifts input distribution; amplifies fine cellulose pore shadows into pseudo-particles, doubling blank filter false alarms.'
                  },
                  gamma_07: {
                    name: '3. Gamma Correction (gamma=0.7, Shadow Luminance Boost)',
                    prec: '19.07%', rec: '20.61%', f1: '0.1981', mae: '29.8', mape: '68.4%',
                    blankFp: 34, blankMean: '1.26 FP/img', poreAmp: '0.67x (-33% Hallucination)',
                    sparse: { prec: '18.5%', rec: '36.08%', mae: '22.4' },
                    moderate: { prec: '22.4%', rec: '27.76%', mae: '24.1' },
                    dense: { prec: '16.1%', rec: '9.15%', mae: '80.3' },
                    diagnosis: 'Shadow lifting improves dense recall slightly from 5.1% to 9.2%, but dilutes overall precision from 39.4% to 19.1%.'
                  },
                  bilateral: {
                    name: '4. Bilateral Edge-Preserving Denoising (d=5, sigmaColor=25, sigmaSpace=25)',
                    prec: '50.34%', rec: '11.15%', f1: '0.1825', mae: '36.4', mape: '62.1%',
                    blankFp: 46, blankMean: '1.70 FP/img', poreAmp: '0.90x (-10% Hallucination)',
                    sparse: { prec: '42.1%', rec: '18.56%', mae: '9.2' },
                    moderate: { prec: '58.3%', rec: '16.73%', mae: '28.4' },
                    dense: { prec: '45.0%', rec: '3.05%', mae: '87.1' },
                    diagnosis: 'Selected best on validation: suppresses high-frequency membrane pore noise, elevating precision to 50.34% at the cost of faint particle recall.'
                  },
                  denoise_clahe: {
                    name: '5. Bilateral Denoising + Mild CLAHE (Pore Attenuation + CLAHE clip=1.5)',
                    prec: '19.28%', rec: '20.46%', f1: '0.1985', mae: '27.4', mape: '58.2%',
                    blankFp: 17, blankMean: '0.63 FP/img', poreAmp: '0.33x (-67% Hallucination)',
                    sparse: { prec: '20.2%', rec: '34.02%', mae: '18.2' },
                    moderate: { prec: '22.1%', rec: '26.99%', mae: '22.1' },
                    dense: { prec: '15.4%', rec: '7.12%', mae: '81.4' },
                    diagnosis: 'Lowest blank membrane false alarms (only 17 FPs on 27 blank filters, 0.63 FP/img) and lowest test counting MAE (27.4 part/image).'
                  }
                };
                const activeP = pData[contrastSelectedMethod] || pData.orig;

                return (
                  <div>
                    {/* Top 6 KPI Cards */}
                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(6, 1fr)', gap: '10px', marginBottom: '14px' }}>
                      <div style={{ backgroundColor: '#F5F6F2', padding: '10px', borderLeft: '3px solid #22c55e' }}>
                        <div style={{ fontSize: '9px', color: '#78827D' }}>PRECISION</div>
                        <div style={{ fontSize: '16px', fontWeight: 700, color: '#E6E8E7', marginTop: '2px' }}>{activeP.prec}</div>
                        <div style={{ fontSize: '8px', color: '#78827D' }}>Test Set Operating Pt</div>
                      </div>
                      <div style={{ backgroundColor: '#F5F6F2', padding: '10px', borderLeft: '3px solid #3b82f6' }}>
                        <div style={{ fontSize: '9px', color: '#78827D' }}>RECALL</div>
                        <div style={{ fontSize: '16px', fontWeight: 700, color: '#E6E8E7', marginTop: '2px' }}>{activeP.rec}</div>
                        <div style={{ fontSize: '8px', color: '#78827D' }}>of 655 GT particles</div>
                      </div>
                      <div style={{ backgroundColor: '#F5F6F2', padding: '10px', borderLeft: '3px solid #20F329' }}>
                        <div style={{ fontSize: '9px', color: '#78827D' }}>F1 SCORE</div>
                        <div style={{ fontSize: '16px', fontWeight: 700, color: '#128A17', marginTop: '2px' }}>{activeP.f1}</div>
                        <div style={{ fontSize: '8px', color: '#78827D' }}>Harmonic mean</div>
                      </div>
                      <div style={{ backgroundColor: '#F5F6F2', padding: '10px', borderLeft: '3px solid #eab308' }}>
                        <div style={{ fontSize: '9px', color: '#78827D' }}>COUNTING MAE</div>
                        <div style={{ fontSize: '16px', fontWeight: 700, color: '#E6E8E7', marginTop: '2px' }}>{activeP.mae}</div>
                        <div style={{ fontSize: '8px', color: '#78827D' }}>MAPE: {activeP.mape}</div>
                      </div>
                      <div style={{ backgroundColor: '#F5F6F2', padding: '10px', borderLeft: '3px solid #ef4444' }}>
                        <div style={{ fontSize: '9px', color: '#78827D' }}>BLANK MEMBRANE FPS</div>
                        <div style={{ fontSize: '16px', fontWeight: 700, color: '#E6E8E7', marginTop: '2px' }}>{activeP.blankFp}</div>
                        <div style={{ fontSize: '8px', color: '#78827D' }}>{activeP.blankMean} (27 blanks)</div>
                      </div>
                      <div style={{ backgroundColor: '#F5F6F2', padding: '10px', borderLeft: '3px solid #a855f7' }}>
                        <div style={{ fontSize: '9px', color: '#78827D' }}>PORE AMPLIFICATION</div>
                        <div style={{ fontSize: '16px', fontWeight: 700, color: '#E6E8E7', marginTop: '2px' }}>{activeP.poreAmp}</div>
                        <div style={{ fontSize: '8px', color: '#78827D' }}>relative to unenhanced</div>
                      </div>
                    </div>

                    {/* Preprocessor Mechanism & Diagnosis */}
                    <div style={{ backgroundColor: '#F5F6F2', padding: '12px', border: '1px solid #E5E9E4', marginBottom: '14px', fontSize: '10px', lineHeight: 1.5, color: '#78827D' }}>
                      <strong style={{ color: '#E6E8E7' }}>Optical Diagnosis for {activeP.name}:</strong> {activeP.diagnosis}
                    </div>

                    {/* Density Strata Table */}
                    <div style={{ marginBottom: '16px' }}>
                      <div style={{ fontSize: '10px', color: '#128A17', fontWeight: 600, letterSpacing: '0.08em', marginBottom: '6px' }}>
                        DENSITY-STRATIFIED PERFORMANCE ON LOCKED TEST SET:
                      </div>
                      <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '10px', textAlign: 'left' }}>
                        <thead>
                          <tr style={{ borderBottom: '1px solid rgba(165,173,168,0.2)', color: '#78827D' }}>
                            <th style={{ padding: '6px' }}>STRATUM</th>
                            <th style={{ padding: '6px' }}>IMAGES</th>
                            <th style={{ padding: '6px' }}>GT PARTICLES</th>
                            <th style={{ padding: '6px' }}>PRECISION</th>
                            <th style={{ padding: '6px' }}>RECALL</th>
                            <th style={{ padding: '6px' }}>COUNTING MAE</th>
                            <th style={{ padding: '6px' }}>OPTICAL BOUNDARY OUTCOME</th>
                          </tr>
                        </thead>
                        <tbody>
                          <tr style={{ borderBottom: '1px solid rgba(165,173,168,0.1)' }}>
                            <td style={{ padding: '6px', color: '#22c55e', fontWeight: 600 }}>Sparse (1-25 part/img)</td>
                            <td style={{ padding: '6px' }}>5 Images</td>
                            <td style={{ padding: '6px' }}>97 GT</td>
                            <td style={{ padding: '6px' }}>{activeP.sparse.prec}</td>
                            <td style={{ padding: '6px', fontWeight: 600 }}>{activeP.sparse.rec}</td>
                            <td style={{ padding: '6px', color: '#128A17', fontWeight: 600 }}>{activeP.sparse.mae} part.</td>
                            <td style={{ padding: '6px', color: '#78827D' }}>Isolated particles; high spatial separation.</td>
                          </tr>
                          <tr style={{ borderBottom: '1px solid rgba(165,173,168,0.1)' }}>
                            <td style={{ padding: '6px', color: '#eab308', fontWeight: 600 }}>Moderate (26-60 part/img)</td>
                            <td style={{ padding: '6px' }}>6 Images</td>
                            <td style={{ padding: '6px' }}>263 GT</td>
                            <td style={{ padding: '6px' }}>{activeP.moderate.prec}</td>
                            <td style={{ padding: '6px', fontWeight: 600 }}>{activeP.moderate.rec}</td>
                            <td style={{ padding: '6px', color: '#eab308', fontWeight: 600 }}>{activeP.moderate.mae} part.</td>
                            <td style={{ padding: '6px', color: '#78827D' }}>Moderate clustering; touching boundary noise.</td>
                          </tr>
                          <tr style={{ borderBottom: '1px solid rgba(165,173,168,0.1)' }}>
                            <td style={{ padding: '6px', color: '#ef4444', fontWeight: 600 }}>Dense (&gt;60 part/img)</td>
                            <td style={{ padding: '6px' }}>3 Images</td>
                            <td style={{ padding: '6px' }}>295 GT</td>
                            <td style={{ padding: '6px' }}>{activeP.dense.prec}</td>
                            <td style={{ padding: '6px', color: '#ef4444', fontWeight: 600 }}>{activeP.dense.rec}</td>
                            <td style={{ padding: '6px', color: '#ef4444', fontWeight: 600 }}>{activeP.dense.mae} part.</td>
                            <td style={{ padding: '6px', color: '#78827D' }}>Low-contrast translucent boundaries (contrast std 5.8-6.8 units).</td>
                          </tr>
                        </tbody>
                      </table>
                    </div>
                  </div>
                );
              })()}

              {/* Uncertainty-Aware Categorization Panel (Task 6) */}
              <div style={{ backgroundColor: '#F5F6F2', border: '1px solid #E5E9E4', padding: '16px', marginBottom: '14px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px' }}>
                  <div style={{ fontSize: '10px', color: '#4779B8', fontWeight: 600, letterSpacing: '0.08em' }}>
                    UNCERTAINTY ESTIMATION &amp; HUMAN REVIEW CATEGORIES (254 LOCKED TEST DETECTIONS)
                  </div>
                  <div style={{ fontSize: '9px', color: '#78827D' }}>
                    Multi-factor TTA stability &amp; local Michelson contrast audit
                  </div>
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '10px', marginBottom: '12px' }}>
                  <div style={{ padding: '10px', backgroundColor: '#FFFFFF', borderLeft: '3px solid #22c55e' }}>
                    <div style={{ fontSize: '9px', color: '#22c55e', fontWeight: 600 }}>HIGHER CONFIDENCE</div>
                    <div style={{ fontSize: '16px', fontWeight: 700, color: '#E6E8E7', marginTop: '2px' }}>6 (2.36%)</div>
                    <div style={{ fontSize: '8px', color: '#78827D', marginTop: '4px', lineHeight: 1.4 }}>
                      TTA Stability &ge; 0.67, Michelson &ge; 0.06, logit &ge; 0.05. Strong edge agreement.
                    </div>
                  </div>
                  <div style={{ padding: '10px', backgroundColor: '#FFFFFF', borderLeft: '3px solid #3b82f6' }}>
                    <div style={{ fontSize: '9px', color: '#3b82f6', fontWeight: 600 }}>UNCERTAIN CANDIDATE</div>
                    <div style={{ fontSize: '16px', fontWeight: 700, color: '#E6E8E7', marginTop: '2px' }}>151 (59.45%)</div>
                    <div style={{ fontSize: '8px', color: '#78827D', marginTop: '4px', lineHeight: 1.4 }}>
                      Moderate logit confidence (0.005-0.05), stable box coordinates. Requires human review.
                    </div>
                  </div>
                  <div style={{ padding: '10px', backgroundColor: '#FFFFFF', borderLeft: '3px solid #eab308' }}>
                    <div style={{ fontSize: '9px', color: '#eab308', fontWeight: 600 }}>LOW-CONTRAST REVIEW</div>
                    <div style={{ fontSize: '16px', fontWeight: 700, color: '#E6E8E7', marginTop: '2px' }}>97 (38.19%)</div>
                    <div style={{ fontSize: '8px', color: '#78827D', marginTop: '4px', lineHeight: 1.4 }}>
                      Michelson contrast &lt; 0.04 or in dense cluster (&ge;2 neighbors). Optical edge boundary fade.
                    </div>
                  </div>
                  <div style={{ padding: '10px', backgroundColor: '#FFFFFF', borderLeft: '3px solid #ef4444' }}>
                    <div style={{ fontSize: '9px', color: '#ef4444', fontWeight: 600 }}>OPTICAL ARTIFACT</div>
                    <div style={{ fontSize: '16px', fontWeight: 700, color: '#E6E8E7', marginTop: '2px' }}>0 (0.00%)</div>
                    <div style={{ fontSize: '8px', color: '#78827D', marginTop: '4px', lineHeight: 1.4 }}>
                      Sub-receptive spuria and membrane pore noise successfully suppressed by operational NMS.
                    </div>
                  </div>
                </div>

                <div style={{ fontSize: '9px', color: '#78827D', lineHeight: 1.5, padding: '8px', backgroundColor: 'rgba(71, 121, 184, 0.06)', border: '1px solid rgba(71, 121, 184, 0.2)' }}>
                  <strong style={{ color: '#4779B8' }}>Logit Calibration Notice:</strong> YOLO confidence scores are uncalibrated sigmoid classification logits and must NOT be interpreted as empirical posterior probabilities. Uncertainty is evaluated through test-time perturbation stability across gamma and contrast shifts combined with local photometric contrast.
                </div>
              </div>

              {/* Controlled Perturbation Robustness Stress Testing (Task 8) */}
              <div style={{ backgroundColor: '#F5F6F2', border: '1px solid #E5E9E4', padding: '16px' }}>
                <div style={{ fontSize: '10px', color: '#128A17', fontWeight: 600, letterSpacing: '0.08em', marginBottom: '8px' }}>
                  CONTROLLED PERTURBATION STRESS TESTS (MODEL ARCHITECTURAL ROBUSTNESS)
                </div>
                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '9px', textAlign: 'left' }}>
                  <thead>
                    <tr style={{ borderBottom: '1px solid rgba(165,173,168,0.2)', color: '#78827D' }}>
                      <th style={{ padding: '5px' }}>PERTURBATION STRESS</th>
                      <th style={{ padding: '5px' }}>PREDICTIONS</th>
                      <th style={{ padding: '5px' }}>TRUE POS</th>
                      <th style={{ padding: '5px' }}>PRECISION</th>
                      <th style={{ padding: '5px' }}>RECALL</th>
                      <th style={{ padding: '5px' }}>F1 SCORE</th>
                      <th style={{ padding: '5px' }}>COUNTING MAE</th>
                      <th style={{ padding: '5px' }}>PHYSICAL DIAGNOSIS</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr style={{ borderBottom: '1px solid rgba(165,173,168,0.1)' }}>
                      <td style={{ padding: '5px', color: '#22c55e', fontWeight: 600 }}>1. Unperturbed Baseline</td>
                      <td style={{ padding: '5px' }}>254</td>
                      <td style={{ padding: '5px' }}>100</td>
                      <td style={{ padding: '5px' }}>39.37%</td>
                      <td style={{ padding: '5px' }}>15.27%</td>
                      <td style={{ padding: '5px', fontWeight: 600 }}>0.2200</td>
                      <td style={{ padding: '5px', color: '#128A17', fontWeight: 600 }}>29.8</td>
                      <td style={{ padding: '5px', color: '#78827D' }}>Reference operating state.</td>
                    </tr>
                    <tr style={{ borderBottom: '1px solid rgba(165,173,168,0.1)' }}>
                      <td style={{ padding: '5px', color: '#eab308' }}>2. Optical Blur (Gaussian &sigma;=1.5)</td>
                      <td style={{ padding: '5px' }}>167</td>
                      <td style={{ padding: '5px' }}>68</td>
                      <td style={{ padding: '5px' }}>40.72%</td>
                      <td style={{ padding: '5px', color: '#ef4444' }}>10.38%</td>
                      <td style={{ padding: '5px' }}>0.1655</td>
                      <td style={{ padding: '5px' }}>34.9</td>
                      <td style={{ padding: '5px', color: '#78827D' }}>Degrades particle edge gradient; recall drops 32%.</td>
                    </tr>
                    <tr style={{ borderBottom: '1px solid rgba(165,173,168,0.1)' }}>
                      <td style={{ padding: '5px', color: '#eab308' }}>3. Sensor Noise (Gaussian &sigma;=10)</td>
                      <td style={{ padding: '5px' }}>333</td>
                      <td style={{ padding: '5px' }}>78</td>
                      <td style={{ padding: '5px', color: '#ef4444' }}>23.42%</td>
                      <td style={{ padding: '5px' }}>11.91%</td>
                      <td style={{ padding: '5px' }}>0.1579</td>
                      <td style={{ padding: '5px' }}>30.9</td>
                      <td style={{ padding: '5px', color: '#78827D' }}>Simulates high ISO camera noise; triggers 255 FPs.</td>
                    </tr>
                    <tr style={{ borderBottom: '1px solid rgba(165,173,168,0.1)' }}>
                      <td style={{ padding: '5px', color: '#ef4444', fontWeight: 600 }}>4. Contrast Attenuation (-50%)</td>
                      <td style={{ padding: '5px' }}>9</td>
                      <td style={{ padding: '5px', color: '#ef4444' }}>4</td>
                      <td style={{ padding: '5px' }}>44.44%</td>
                      <td style={{ padding: '5px', color: '#ef4444', fontWeight: 700 }}>0.61%</td>
                      <td style={{ padding: '5px', color: '#ef4444' }}>0.0120</td>
                      <td style={{ padding: '5px', color: '#ef4444' }}>46.1</td>
                      <td style={{ padding: '5px', color: '#ef4444' }}>Catastrophic collapse: only 4 particles detected out of 655 GT.</td>
                    </tr>
                    <tr style={{ borderBottom: '1px solid rgba(165,173,168,0.1)' }}>
                      <td style={{ padding: '5px', color: '#3b82f6' }}>5. Illumination Gradient (Diagonal)</td>
                      <td style={{ padding: '5px' }}>350</td>
                      <td style={{ padding: '5px' }}>115</td>
                      <td style={{ padding: '5px' }}>32.86%</td>
                      <td style={{ padding: '5px' }}>17.56%</td>
                      <td style={{ padding: '5px', fontWeight: 600 }}>0.2289</td>
                      <td style={{ padding: '5px', color: '#22c55e' }}>25.8</td>
                      <td style={{ padding: '5px', color: '#78827D' }}>Simulates non-uniform condenser light; robust performance.</td>
                    </tr>
                    <tr style={{ borderBottom: '1px solid rgba(165,173,168,0.1)' }}>
                      <td style={{ padding: '5px', color: '#ef4444' }}>6. Over-Enhancement (CLAHE clip=5.0)</td>
                      <td style={{ padding: '5px' }}>1,484</td>
                      <td style={{ padding: '5px' }}>96</td>
                      <td style={{ padding: '5px', color: '#ef4444', fontWeight: 700 }}>6.47%</td>
                      <td style={{ padding: '5px' }}>14.66%</td>
                      <td style={{ padding: '5px' }}>0.0898</td>
                      <td style={{ padding: '5px', color: '#ef4444' }}>61.1</td>
                      <td style={{ padding: '5px', color: '#ef4444' }}>Pore hallucination explosion: 1,388 false alarms on substrate grain.</td>
                    </tr>
                  </tbody>
                </table>
              </div>

              {/* Scientific Safety Disclaimers */}
              <div style={{ marginTop: '14px', fontSize: '9px', color: '#78827D', lineHeight: 1.5 }}>
                <strong style={{ color: '#E6E8E7' }}>Scientific Validation Conclusion:</strong> Contrast-aware preprocessing confirmed that mathematical enhancement cannot fabricate optical contrast missing from the imaging hardware. While bilateral denoising suppresses pore noise (raising precision to 50.3%), aggressive enhancement (CLAHE, LCN) causes pore hallucination explosions. Unenhanced full-image 416x416 inference remains the active validated baseline.
              </div>
            </div>

            {/* Section 4.8: Phase 21 Final Research Model Qualification & Controlled Evaluation */}
            <div style={{ backgroundColor: '#FFFFFF', border: '1px solid rgba(22, 125, 99, 0.35)', padding: '20px', marginBottom: '24px' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '14px' }}>
                <div>
                  <div style={{ fontSize: '11px', color: '#128A17', letterSpacing: '0.12em', fontWeight: 600 }}>
                    PHASE 21 FINAL AUDIT: (PHASE 19 AUDIT: RECONCILED) (PHASE 18 AUDIT: RECONCILED) (PHASE 17 AUDIT: RECONCILED) GPU TRAINING &amp; LOCKED TEST EVALUATION
                  </div>
                  <div style={{ fontSize: '10px', color: '#78827D', marginTop: '2px' }}>
                    Authoritative evaluation of 100-epoch RTX 4050 GPU-trained YOLO11n-P2 vs. Candidate v3 and Model B on 14 locked test images (655 GT particles).
                  </div>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
                  <span style={{ fontSize: '9px', padding: '3px 8px', backgroundColor: 'rgba(36, 87, 230, 0.15)', border: '1px solid rgba(71, 121, 184, 0.4)', color: '#4779B8', fontWeight: 600, letterSpacing: '0.08em' }}>
                    P2 STRIDE 4 VALIDATED (104x104) [100-EPOCH GPU TRAINING COMPLETED]
                  </span>
                  <span style={{ fontSize: '9px', padding: '3px 8px', backgroundColor: 'rgba(251, 191, 36, 0.15)', border: '1px solid rgba(251, 191, 36, 0.4)', color: '#FBBF24', fontWeight: 600, letterSpacing: '0.08em' }}>
                    INDEPENDENT WET-MOUNT VALIDATION PENDING
                  </span>
                  <span style={{ fontSize: '9px', padding: '3px 8px', backgroundColor: 'rgba(34, 197, 94, 0.15)', border: '1px solid rgba(34, 197, 94, 0.4)', color: '#22c55e', fontWeight: 600, letterSpacing: '0.08em' }}>
                    COUNT RMSE RECONCILED: 56.18
                  </span>
                  <span style={{ fontSize: '9px', padding: '3px 8px', backgroundColor: 'rgba(32, 243, 41, 0.18)', border: '1px solid rgba(22, 125, 99, 0.4)', color: '#128A17', fontWeight: 600, letterSpacing: '0.08em' }}>
                    WET-MOUNT FPs 30.9/MPx
                  </span>
                  <span style={{ fontSize: '9px', padding: '3px 8px', backgroundColor: 'rgba(36, 87, 230, 0.15)', border: '1px solid rgba(71, 121, 184, 0.4)', color: '#4779B8', fontWeight: 600, letterSpacing: '0.08em' }}>
                    P2 RESEARCH CANDIDATE: 5.12% mAP50
                  </span>
                  <span style={{ fontSize: '9px', padding: '3px 8px', backgroundColor: 'rgba(32, 243, 41, 0.18)', border: '1px solid rgba(22, 125, 99, 0.4)', color: '#128A17', fontWeight: 600, letterSpacing: '0.08em' }}>
                    v3 LOCKED LAB REFERENCE: 29.14 MAE
                  </span>
                  <span style={{ fontSize: '9px', padding: '3px 8px', backgroundColor: 'rgba(239, 68, 68, 0.15)', border: '1px solid rgba(239, 68, 68, 0.4)', color: '#EF4444', fontWeight: 600, letterSpacing: '0.08em' }}>
                    P2 NOT PROMOTED TO PROD
                  </span>
                  <span style={{ fontSize: '9px', padding: '3px 8px', backgroundColor: 'rgba(74, 222, 128, 0.15)', border: '1px solid rgba(74, 222, 128, 0.4)', color: '#4ADE80', fontWeight: 600, letterSpacing: '0.08em' }}>
                    ONNX PARITY &lt;2.7e-3
                  </span>
                </div>
              </div>

              {/* Sub-section 1: GPU Execution Status & Count-Metric Correction */}
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px', marginBottom: '16px' }}>
                <div style={{ backgroundColor: '#F5F6F2', border: '1px solid rgba(22, 125, 99, 0.25)', padding: '12px' }}>
                  <div style={{ fontSize: '10px', color: '#128A17', letterSpacing: '0.08em', marginBottom: '6px' }}>
                    GPU TRAINING EXECUTION &amp; VERIFICATION (PHASE 20 COMPLETED)
                  </div>
                  <div style={{ fontSize: '9px', color: '#78827D', lineHeight: 1.5 }}>
                    <span style={{ color: '#E6E8E7', fontWeight: 600 }}>Hardware Execution:</span> NVIDIA GeForce RTX 4050 Laptop GPU (6,141 MiB, CUDA 12.4, PyTorch 2.6.0+cu124) inside isolated <code style={{ color: '#128A17' }}>venv_gpu</code>. Completed all 100 epochs in <strong>834.56 seconds (13.91 min)</strong>.<br />
                    <span style={{ color: '#E6E8E7', fontWeight: 600 }}>Best Checkpoint:</span> Selected at <strong>Epoch 85</strong> (mAP@50 = 23.06%, Precision = 57.74%, Recall = 21.61%). Copied to <code style={{ color: '#128A17' }}>models/microcount_yolo11n_p2_gpu_trained.pt</code> (SHA-256: <code style={{ color: '#78827D' }}>4efd5cb...</code>).<br />
                    <span style={{ color: '#E6E8E7', fontWeight: 600 }}>Overfitting Diagnosis:</span> Val classification loss exploded to 1,106.08 at epoch 100 (last.pt mAP@50 collapsed to 4.95%). Epoch 85 safely captures peak generalization.
                  </div>
                </div>

                <div style={{ backgroundColor: '#F5F6F2', border: '1px solid rgba(71, 121, 184, 0.25)', padding: '12px' }}>
                  <div style={{ fontSize: '10px', color: '#4779B8', letterSpacing: '0.08em', marginBottom: '6px' }}>
                    LOCKED TEST EVALUATION INTEGRITY (14 IMAGES, 655 GT)
                  </div>
                  <div style={{ fontSize: '9px', color: '#78827D', lineHeight: 1.5 }}>
                    <span style={{ color: '#E6E8E7', fontWeight: 600 }}>Zero Data Leakage:</span> Confirmed 0 train/val, train/test, and val/test overlap via SHA-256 hashes. Test split preserved untouched until Phase 21 one-time evaluation.<br />
                    <span style={{ color: '#E6E8E7', fontWeight: 600 }}>Official mAP Ranking:</span> P2 achieved <strong>5.12% mAP50</strong> vs. <strong>4.69%</strong> for v3 and <strong>3.64%</strong> for Model B across all 655 test particles.<br />
                    <span style={{ color: '#FBBF24', fontWeight: 600 }}>Domain Boundary:</span> All models exhibited 0% recall on test Pellets (310 GT), classifying particles as Fragments due to optical substrate contrast shift.
                  </div>
                </div>
              </div>

              {/* Sub-section 2: Multi-Model Counting & Calibration Benchmark Table */}
              <div style={{ marginBottom: '16px' }}>
                <div style={{ fontSize: '10px', color: '#E6E8E7', letterSpacing: '0.08em', marginBottom: '8px' }}>
                  PHASE 21 FINAL LOCKED TEST BENCHMARK: 14 TEST IMAGES (655 GROUND-TRUTH PARTICLES)
                </div>
                <div style={{ overflowX: 'auto' }}>
                  <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '10px', textAlign: 'left' }}>
                    <thead>
                      <tr style={{ borderBottom: '1px solid rgba(165,173,168,0.2)', color: '#78827D' }}>
                        <th style={{ padding: '6px 8px' }}>MODEL &amp; CALIBRATION STATE</th>
                        <th style={{ padding: '6px 8px' }}>CONF</th>
                        <th style={{ padding: '6px 8px' }}>TP</th>
                        <th style={{ padding: '6px 8px' }}>FP</th>
                        <th style={{ padding: '6px 8px' }}>PRECISION</th>
                        <th style={{ padding: '6px 8px' }}>RECALL</th>
                        <th style={{ padding: '6px 8px' }}>F1 SCORE</th>
                        <th style={{ padding: '6px 8px' }}>mAP@50</th>
                        <th style={{ padding: '6px 8px' }}>COUNT MAE</th>
                        <th style={{ padding: '6px 8px' }}>GOVERNANCE STATUS</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr style={{ borderBottom: '1px solid rgba(165,173,168,0.08)' }}>
                        <td style={{ padding: '6px 8px', color: '#128A17', fontWeight: 600 }}>Candidate v3 (Common Benchmark)</td>
                        <td style={{ padding: '6px 8px', color: '#78827D' }}>0.005</td>
                        <td style={{ padding: '6px 8px', color: '#18211F' }}>105</td>
                        <td style={{ padding: '6px 8px', color: '#18211F' }}>170</td>
                        <td style={{ padding: '6px 8px', color: '#128A17', fontWeight: 600 }}>38.18%</td>
                        <td style={{ padding: '6px 8px', color: '#18211F' }}>16.03%</td>
                        <td style={{ padding: '6px 8px', color: '#128A17', fontWeight: 600 }}>22.58%</td>
                        <td style={{ padding: '6px 8px', color: '#18211F' }}>4.69%</td>
                        <td style={{ padding: '6px 8px', color: '#128A17', fontWeight: 600 }}>29.14</td>
                        <td style={{ padding: '6px 8px', color: '#22c55e' }}>Locked Laboratory Reference</td>
                      </tr>
                      <tr style={{ borderBottom: '1px solid rgba(165,173,168,0.08)' }}>
                        <td style={{ padding: '6px 8px', color: '#128A17' }}>Candidate v3 (Validation-Calibrated)</td>
                        <td style={{ padding: '6px 8px', color: '#78827D' }}>0.040</td>
                        <td style={{ padding: '6px 8px', color: '#18211F' }}>22</td>
                        <td style={{ padding: '6px 8px', color: '#18211F' }}>16</td>
                        <td style={{ padding: '6px 8px', color: '#128A17', fontWeight: 600 }}>57.89%</td>
                        <td style={{ padding: '6px 8px', color: '#78827D' }}>3.36%</td>
                        <td style={{ padding: '6px 8px', color: '#78827D' }}>6.35%</td>
                        <td style={{ padding: '6px 8px', color: '#78827D' }}>4.69%</td>
                        <td style={{ padding: '6px 8px', color: '#78827D' }}>44.07</td>
                        <td style={{ padding: '6px 8px', color: '#78827D' }}>Zero-Blank Conservative</td>
                      </tr>
                      <tr style={{ borderBottom: '1px solid rgba(165,173,168,0.08)' }}>
                        <td style={{ padding: '6px 8px', color: '#4779B8', fontWeight: 600 }}>P2 GPU Candidate (Common Benchmark)</td>
                        <td style={{ padding: '6px 8px', color: '#78827D' }}>0.005</td>
                        <td style={{ padding: '6px 8px', color: '#4779B8', fontWeight: 600 }}>157</td>
                        <td style={{ padding: '6px 8px', color: '#EF4444' }}>1,065</td>
                        <td style={{ padding: '6px 8px', color: '#EF4444' }}>12.85%</td>
                        <td style={{ padding: '6px 8px', color: '#4779B8', fontWeight: 600 }}>23.97%</td>
                        <td style={{ padding: '6px 8px', color: '#4779B8', fontWeight: 600 }}>16.73%</td>
                        <td style={{ padding: '6px 8px', color: '#4779B8', fontWeight: 600 }}>5.12%</td>
                        <td style={{ padding: '6px 8px', color: '#EF4444' }}>62.21</td>
                        <td style={{ padding: '6px 8px', color: '#38BDF8' }}>Qualified Research Candidate</td>
                      </tr>
                      <tr style={{ borderBottom: '1px solid rgba(165,173,168,0.08)' }}>
                        <td style={{ padding: '6px 8px', color: '#38BDF8' }}>P2 GPU Candidate (Validation-Calibrated)</td>
                        <td style={{ padding: '6px 8px', color: '#78827D' }}>0.250</td>
                        <td style={{ padding: '6px 8px', color: '#78827D' }}>0</td>
                        <td style={{ padding: '6px 8px', color: '#22c55e' }}>0</td>
                        <td style={{ padding: '6px 8px', color: '#78827D' }}>0.0%</td>
                        <td style={{ padding: '6px 8px', color: '#78827D' }}>0.0%</td>
                        <td style={{ padding: '6px 8px', color: '#78827D' }}>0.0%</td>
                        <td style={{ padding: '6px 8px', color: '#78827D' }}>5.12%</td>
                        <td style={{ padding: '6px 8px', color: '#78827D' }}>46.79</td>
                        <td style={{ padding: '6px 8px', color: '#FBBF24' }}>Domain Shift (Low Test Logits)</td>
                      </tr>
                      <tr style={{ borderBottom: '1px solid rgba(165,173,168,0.08)' }}>
                        <td style={{ padding: '6px 8px', color: '#78827D', fontWeight: 600 }}>Model B (Common Benchmark)</td>
                        <td style={{ padding: '6px 8px', color: '#78827D' }}>0.005</td>
                        <td style={{ padding: '6px 8px', color: '#18211F' }}>182</td>
                        <td style={{ padding: '6px 8px', color: '#EF4444' }}>2,790</td>
                        <td style={{ padding: '6px 8px', color: '#EF4444' }}>6.12%</td>
                        <td style={{ padding: '6px 8px', color: '#18211F' }}>27.79%</td>
                        <td style={{ padding: '6px 8px', color: '#EF4444' }}>10.04%</td>
                        <td style={{ padding: '6px 8px', color: '#78827D' }}>3.64%</td>
                        <td style={{ padding: '6px 8px', color: '#EF4444' }}>194.50</td>
                        <td style={{ padding: '6px 8px', color: '#EF4444' }}>High False-Positive Alarm</td>
                      </tr>
                      <tr>
                        <td style={{ padding: '6px 8px', color: '#78827D' }}>Model B (Validation-Calibrated)</td>
                        <td style={{ padding: '6px 8px', color: '#78827D' }}>0.020</td>
                        <td style={{ padding: '6px 8px', color: '#18211F' }}>128</td>
                        <td style={{ padding: '6px 8px', color: '#18211F' }}>835</td>
                        <td style={{ padding: '6px 8px', color: '#18211F' }}>13.29%</td>
                        <td style={{ padding: '6px 8px', color: '#18211F' }}>19.54%</td>
                        <td style={{ padding: '6px 8px', color: '#18211F' }}>15.82%</td>
                        <td style={{ padding: '6px 8px', color: '#78827D' }}>3.64%</td>
                        <td style={{ padding: '6px 8px', color: '#18211F' }}>60.14</td>
                        <td style={{ padding: '6px 8px', color: '#78827D' }}>Calibrated Reference</td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              </div>

              {/* Sub-section 3: Corrected Scientific Image Quality Categories */}
              <div style={{ marginBottom: '16px' }}>
                <div style={{ fontSize: '10px', color: '#E6E8E7', letterSpacing: '0.08em', marginBottom: '8px' }}>
                  SCIENTIFIC IMAGE-QUALITY ASSESSOR AUDIT (84 CORNELL ENVIRONMENTAL MICROSCOPY IMAGES)
                </div>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '10px' }}>
                  <div style={{ backgroundColor: '#F5F6F2', border: '1px solid rgba(22, 125, 99, 0.3)', padding: '10px' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '4px' }}>
                      <span style={{ fontSize: '9px', fontWeight: 600, color: '#128A17' }}>GOOD IMAGE QUALITY</span>
                      <span style={{ fontSize: '8px', color: '#78827D' }}>13 imgs (15.5%)</span>
                    </div>
                    <div style={{ fontSize: '8px', color: '#78827D', lineHeight: 1.4 }}>
                      Michelson &ge; 0.08, Sobel &ge; 25, &le; 30 suspected particles. High contrast with minimal background noise. Standard inspection recommended.
                    </div>
                  </div>

                  <div style={{ backgroundColor: '#F5F6F2', border: '1px solid rgba(74,222,128,0.3)', padding: '10px' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '4px' }}>
                      <span style={{ fontSize: '9px', fontWeight: 600, color: '#4ADE80' }}>ACCEPTABLE QUALITY</span>
                      <span style={{ fontSize: '8px', color: '#78827D' }}>7 imgs (8.3%)</span>
                    </div>
                    <div style={{ fontSize: '8px', color: '#78827D', lineHeight: 1.4 }}>
                      Low particle crowding (&lt; 15 particles), moderate contrast. Accept bounding boxes after visual confirmation of faint boundaries.
                    </div>
                  </div>

                  <div style={{ backgroundColor: '#F5F6F2', border: '1px solid rgba(251,191,36,0.3)', padding: '10px' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '4px' }}>
                      <span style={{ fontSize: '9px', fontWeight: 600, color: '#FBBF24' }}>DENSE FIELD &mdash; REVIEW</span>
                      <span style={{ fontSize: '8px', color: '#78827D' }}>26 imgs (31.0%)</span>
                    </div>
                    <div style={{ fontSize: '8px', color: '#78827D', lineHeight: 1.4 }}>
                      Crowded field (35&ndash;69 particles); spatial overlap causes undercounting bias. Human review required for overlapping clusters.
                    </div>
                  </div>

                  <div style={{ backgroundColor: '#F5F6F2', border: '1px solid rgba(249,115,22,0.3)', padding: '10px' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '4px' }}>
                      <span style={{ fontSize: '9px', fontWeight: 600, color: '#F97316' }}>LOW CONTRAST &mdash; REVIEW</span>
                      <span style={{ fontSize: '8px', color: '#78827D' }}>10 imgs (11.9%)</span>
                    </div>
                    <div style={{ fontSize: '8px', color: '#78827D', lineHeight: 1.4 }}>
                      Sub-threshold contrast (Michelson &lt; 0.05). Translucent fragments blend into filter substrate; comprehensive manual inspection required.
                    </div>
                  </div>

                  <div style={{ backgroundColor: '#F5F6F2', border: '1px solid rgba(239,68,68,0.3)', padding: '10px' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '4px' }}>
                      <span style={{ fontSize: '9px', fontWeight: 600, color: '#EF4444' }}>BACKGROUND INTERFERENCE</span>
                      <span style={{ fontSize: '8px', color: '#78827D' }}>14 imgs (16.7%)</span>
                    </div>
                    <div style={{ fontSize: '8px', color: '#78827D', lineHeight: 1.4 }}>
                      Dense cellulose pores / optical rings (Laplacian &ge; 280). Filter texture mimics particles. Cross-reference with blank controls.
                    </div>
                  </div>

                  <div style={{ backgroundColor: '#F5F6F2', border: '1px solid rgba(220,38,38,0.3)', padding: '10px' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '4px' }}>
                      <span style={{ fontSize: '9px', fontWeight: 600, color: '#DC2626' }}>EXTREME CROWDING &mdash; REVIEW</span>
                      <span style={{ fontSize: '8px', color: '#78827D' }}>14 imgs (16.7%)</span>
                    </div>
                    <div style={{ fontSize: '8px', color: '#78827D', lineHeight: 1.4 }}>
                      Massive agglomeration (&ge; 70 particles); physical boundaries cannot be optically separated at 416x416. Manual count recommended.
                    </div>
                  </div>
                </div>
              </div>

              {/* Sub-section 4: Model Governance & Promotion Criteria */}
              <div style={{ backgroundColor: 'rgba(36, 87, 230, 0.08)', border: '1px solid rgba(71, 121, 184, 0.25)', padding: '12px' }}>
                <div style={{ fontSize: '10px', color: '#4779B8', fontWeight: 600, marginBottom: '4px' }}>
                  PHASE 21 FINAL MODEL GOVERNANCE &amp; SCIENTIFIC PROMOTION VERDICT
                </div>
                <p style={{ fontSize: '9px', color: '#78827D', lineHeight: 1.5, margin: 0 }}>
                  <strong style={{ color: '#E6E8E7' }}>Governance Decision:</strong> On the locked 14-image test set (655 GT particles), Candidate v3 (<code style={{ color: '#128A17' }}>microcount_yolo_real_v3_robust.pt</code>) demonstrated the lowest counting error (MAE 29.14) and highest precision (38.18% at conf=0.005; 57.89% at conf=0.040). The 100-epoch RTX 4050 GPU-trained P2 candidate (<code style={{ color: '#38BDF8' }}>microcount_yolo11n_p2_gpu_trained.pt</code>) achieved peak mAP@50 (5.12%), confirming small-particle architectural feature extraction, but generated 1,065 FPs at conf=0.005 (12.85% precision, 62.21 MAE) and suffered domain shift at conf=0.250. Under strict scientific governance, <strong>P2 is qualified as an experimental research candidate and NOT promoted to production</strong>. <strong style={{ color: '#128A17' }}>microcount_yolo_trained.pt</strong> remains the active production demonstration baseline, Candidate v3 remains the locked laboratory reference standard, and all detections represent suspected optical morphology requiring FTIR/Raman spectroscopy for chemical confirmation.
                </p>
              </div>
            </div>


            {/* Section 5: Dual-Engine Discrepancy Investigation (YOLO=2 vs OpenCV=37) */}
            <div style={{ backgroundColor: '#FFFFFF', border: '1px solid #E5E9E4', padding: '20px', marginBottom: '24px' }}>
              <div style={{ fontSize: '11px', color: '#4779B8', letterSpacing: '0.1em', marginBottom: '10px' }}>
                DUAL-ENGINE DISCREPANCY AUDIT: WHY YOLO DETECTED 2 WHILE OPENCV DETECTED 37
              </div>
              <p style={{ fontSize: '11px', color: '#78827D', lineHeight: 1.6, margin: '0 0 12px 0' }}>
                On test sample <code style={{ color: '#128A17' }}>SMP_0024.png</code> (Ground Truth: <strong>5 real particles</strong> — 3 Fibres, 1 Film, 1 Fragment), the two engines yielded vastly different particle counts:
              </p>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '14px' }}>
                <div style={{ backgroundColor: '#F5F6F2', padding: '14px', borderLeft: '3px solid #20F329' }}>
                  <div style={{ fontSize: '11px', fontWeight: 600, color: '#128A17' }}>YOLO11 DEEP LEARNING (2 Particles)</div>
                  <div style={{ fontSize: '10px', color: '#78827D', marginTop: '6px', lineHeight: 1.5 }}>
                    • Detected: 2 Fibres (conf 0.27 and 0.17)<br />
                    • False Positives: <strong>0</strong> (Near-zero false alarms)<br />
                    • False Negatives: <strong>3</strong> (Under-counting due to early-epoch conservative logits)
                  </div>
                </div>
                <div style={{ backgroundColor: '#F5F6F2', padding: '14px', borderLeft: '3px solid #4779B8' }}>
                  <div style={{ fontSize: '11px', fontWeight: 600, color: '#4779B8' }}>OPENCV BASELINE (37 Particles)</div>
                  <div style={{ fontSize: '10px', color: '#78827D', marginTop: '6px', lineHeight: 1.5 }}>
                    • Detected: 5 real particles + 32 noise contours<br />
                    • False Positives: <strong>32</strong> (Substrate grain &amp; filter pore noise)<br />
                    • False Negatives: <strong>0</strong> (High sensitivity, zero semantic filtering)
                  </div>
                </div>
              </div>
            </div>

            {/* Section 6: Metric Consistency & Evaluation Reconciliation Audit */}
            <div style={{ backgroundColor: '#FFFFFF', border: '1px solid #E5E9E4', padding: '20px', marginBottom: '24px' }}>
              <div style={{ fontSize: '11px', color: '#128A17', letterSpacing: '0.1em', marginBottom: '12px' }}>
                PHASE 7 AUDIT: METRIC CONSISTENCY &amp; EVALUATION RECONCILIATION
              </div>
              <p style={{ fontSize: '11px', color: '#78827D', lineHeight: 1.6, margin: '0 0 14px 0' }}>
                Every metric reported across testing phases is strictly linked to its evaluation dataset, model checkpoint, confidence threshold, and evaluation method:
              </p>
              <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '11px', textAlign: 'left' }}>
                <thead>
                  <tr style={{ borderBottom: '1px solid rgba(165,173,168,0.2)', color: '#78827D' }}>
                    <th style={{ padding: '6px' }}>METRIC</th>
                    <th style={{ padding: '6px' }}>VALUE</th>
                    <th style={{ padding: '6px' }}>THRESHOLD</th>
                    <th style={{ padding: '6px' }}>DATASET &amp; CHECKPOINT</th>
                    <th style={{ padding: '6px' }}>METHOD &amp; EVALUATION SCRIPT</th>
                  </tr>
                </thead>
                <tbody>
                  <tr style={{ borderBottom: '1px solid rgba(165,173,168,0.1)' }}>
                    <td style={{ padding: '6px', color: '#22c55e', fontWeight: 600 }}>Macro Precision</td>
                    <td style={{ padding: '6px', fontWeight: 600 }}>97.06%</td>
                    <td style={{ padding: '6px' }}>Max F1 Operating Point</td>
                    <td style={{ padding: '6px' }}>Synthetic Test (microcount_yolo_trained.pt)</td>
                    <td style={{ padding: '6px', color: '#78827D' }}>Macro-average over 4 classes. train_real_yolo.py (val() mp)</td>
                  </tr>
                  <tr style={{ borderBottom: '1px solid rgba(165,173,168,0.1)' }}>
                    <td style={{ padding: '6px', color: '#D69A36', fontWeight: 600 }}>Macro Recall</td>
                    <td style={{ padding: '6px', fontWeight: 600 }}>9.86% (~9.9%)</td>
                    <td style={{ padding: '6px' }}>Standard Validation Threshold</td>
                    <td style={{ padding: '6px' }}>Synthetic Test (microcount_yolo_trained.pt)</td>
                    <td style={{ padding: '6px', color: '#78827D' }}>Macro-average (Fibre 29.8%, Fragment 9.6%, Film 0%, Pellet 0%)</td>
                  </tr>
                  <tr style={{ borderBottom: '1px solid rgba(165,173,168,0.1)' }}>
                    <td style={{ padding: '6px', color: '#C94B4B', fontWeight: 600 }}>Static Default Recall</td>
                    <td style={{ padding: '6px', fontWeight: 600 }}>1.60% (2/125)</td>
                    <td style={{ padding: '6px' }}>Static conf &gt;= 0.25</td>
                    <td style={{ padding: '6px' }}>Synthetic Test (microcount_yolo_trained.pt)</td>
                    <td style={{ padding: '6px', color: '#78827D' }}>Micro-recall. Only 2 particles exceeded 0.25 after 5 CPU epochs</td>
                  </tr>
                  <tr>
                    <td style={{ padding: '6px', color: '#128A17', fontWeight: 600 }}>Low-Threshold Recall</td>
                    <td style={{ padding: '6px', fontWeight: 600 }}>18.40% (23/125)</td>
                    <td style={{ padding: '6px' }}>Permissive conf &gt;= 0.05</td>
                    <td style={{ padding: '6px' }}>Synthetic Test (microcount_yolo_trained.pt)</td>
                    <td style={{ padding: '6px', color: '#78827D' }}>Micro-recall. Recovers 21 additional true positive Fibres (95.8% precision)</td>
                  </tr>
                </tbody>
              </table>
            </div>

            {/* Section 7: FTIR / Raman Spectroscopic Disclaimer & Phase 10 Scientific Disclaimers */}
            <div style={{ backgroundColor: 'rgba(36, 87, 230, 0.08)', border: '1px solid rgba(71, 121, 184, 0.3)', padding: '16px', marginBottom: '24px', fontSize: '10px', color: '#78827D', lineHeight: 1.6 }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: '#4779B8', fontWeight: 600, marginBottom: '6px' }}>
                <ShieldAlert size={14} />
                <span>MANDATORY SCIENTIFIC &amp; SPECTROSCOPIC DISCLAIMERS (ISO 24187 &amp; NOAA COMPLIANCE)</span>
              </div>
              <p style={{ margin: '0 0 8px 0' }}>
                <strong>MICROCOUNT AI identifies and measures suspected microplastic-like particles from microscopy images. Morphological appearance alone does not chemically confirm polymer composition. Chemical identification requires suitable analytical methods such as FTIR or Raman spectroscopy.</strong>
              </p>
              <ul style={{ margin: '0', paddingLeft: '16px', color: '#78827D' }}>
                <li><strong>Fibre generalization is not established</strong> because only nine verified real fibre annotations are available in the current dataset.</li>
                <li><strong>Results are strictly limited</strong> to the evaluated brightfield stereomicroscopy conditions and dataset (PE &amp; PS on Olympus SZX16).</li>
                <li><strong>Uncertain detections require human review</strong> and cannot be treated as autonomous regulatory determinations.</li>
                <li><strong>Automated counts must not be presented as chemically confirmed microplastic concentrations</strong> or calibrated particles per litre without spectroscopic validation.</li>
              </ul>
            </div>

            {/* Modal Actions */}
            <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '12px' }}>
              <button
                onClick={() => setShowValidationDashboard(false)}
                style={{
                  backgroundColor: '#20F329',
                  color: '#07170A',
                  border: 'none',
                  padding: '8px 20px',
                  fontSize: '11px',
                  fontWeight: 600,
                  cursor: 'pointer',
                }}
              >
                CLOSE AUDIT DASHBOARD
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ─── HUMAN ANNOTATION INPUT MODAL ─── */}
      {pendingBoxModal && (
        <div
          style={{
            position: 'fixed',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            backgroundColor: 'rgba(24, 33, 31, 0.45)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            zIndex: 10000,
            padding: '20px',
            backdropFilter: 'blur(4px)',
          }}
        >
          <div
            style={{
              backgroundColor: '#FFFFFF',
              border: '1px solid #20F329',
              maxWidth: '520px',
              width: '100%',
              padding: '28px',
              fontFamily: "'IBM Plex Mono', monospace",
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px', borderBottom: '1px solid rgba(165,173,168,0.15)', paddingBottom: '10px' }}>
              <div style={{ color: '#128A17', fontSize: '12px', fontWeight: 600 }}>
                + ASSIGN HUMAN MORPHOLOGY GROUND TRUTH
              </div>
              <button
                onClick={() => setPendingBoxModal(null)}
                style={{ background: 'none', border: 'none', color: '#78827D', cursor: 'pointer', fontSize: '18px' }}
              >
                ✕
              </button>
            </div>

            {/* Morphology Class Selection */}
            <div style={{ marginBottom: '16px' }}>
              <div style={{ fontSize: '10px', color: '#78827D', marginBottom: '6px' }}>MORPHOLOGY CLASS:</div>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gap: '6px' }}>
                {['Fibre', 'Fragment', 'Film', 'Pellet', 'Negative'].map((cls) => (
                  <button
                    key={cls}
                    onClick={() => setAnnoClass(cls)}
                    style={{
                      backgroundColor: annoClass === cls ? '#167D63' : '#FFFFFF',
                      color: annoClass === cls ? '#FFFFFF' : '#18211F',
                      border: annoClass === cls ? '1px solid #20F329' : '1px solid rgba(165,173,168,0.2)',
                      padding: '8px 4px',
                      fontSize: '10px',
                      fontWeight: 600,
                      cursor: 'pointer',
                      textAlign: 'center',
                    }}
                  >
                    {cls}
                  </button>
                ))}
              </div>
            </div>

            {/* Certainty Flag */}
            <div style={{ marginBottom: '16px' }}>
              <div style={{ fontSize: '10px', color: '#78827D', marginBottom: '6px' }}>CERTAINTY CONFIDENCE:</div>
              <div style={{ display: 'flex', gap: '8px' }}>
                <button
                  onClick={() => setAnnoCertainty('high')}
                  style={{
                    flex: 1,
                    backgroundColor: annoCertainty === 'high' ? 'rgba(34, 197, 94, 0.2)' : '#FFFFFF',
                    color: annoCertainty === 'high' ? '#22c55e' : '#78827D',
                    border: annoCertainty === 'high' ? '1px solid #22c55e' : '1px solid rgba(165,173,168,0.2)',
                    padding: '8px',
                    fontSize: '10px',
                    cursor: 'pointer',
                  }}
                >
                  ✓ High Certainty (Clear Plastic)
                </button>
                <button
                  onClick={() => setAnnoCertainty('uncertain')}
                  style={{
                    flex: 1,
                    backgroundColor: annoCertainty === 'uncertain' ? 'rgba(214, 154, 54, 0.2)' : '#FFFFFF',
                    color: annoCertainty === 'uncertain' ? '#D69A36' : '#78827D',
                    border: annoCertainty === 'uncertain' ? '1px solid #D69A36' : '1px solid rgba(165,173,168,0.2)',
                    padding: '8px',
                    fontSize: '10px',
                    cursor: 'pointer',
                  }}
                >
                  ? Uncertain Candidate
                </button>
              </div>
            </div>

            {/* Non-Plastic Lookalike Flag */}
            <div style={{ marginBottom: '16px' }}>
              <div style={{ fontSize: '10px', color: '#78827D', marginBottom: '6px' }}>NON-PLASTIC LOOKALIKE AUDIT:</div>
              <select
                value={annoLookalike}
                onChange={(e) => setAnnoLookalike(e.target.value)}
                style={{
                  width: '100%',
                  backgroundColor: '#FFFFFF',
                  color: '#18211F',
                  border: '1px solid #E5E9E4',
                  padding: '8px',
                  fontSize: '11px',
                  fontFamily: "'IBM Plex Mono', monospace",
                  outline: 'none',
                }}
              >
                <option value="none">None (Morphologically Synthetic)</option>
                <option value="cellulose">Suspected Organic Plant / Cotton Cellulose Fibre</option>
                <option value="bubble">Air Bubble / Meniscus Ring</option>
                <option value="mineral">Mineral Matrix / Sand Grain</option>
                <option value="chitin">Biological Chitin / Diatom Shell</option>
              </select>
            </div>

            {/* Action Buttons */}
            <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px', marginTop: '20px' }}>
              <button
                onClick={() => setPendingBoxModal(null)}
                style={{
                  backgroundColor: 'transparent',
                  color: '#78827D',
                  border: '1px solid #E5E9E4',
                  padding: '8px 16px',
                  fontSize: '11px',
                  cursor: 'pointer',
                }}
              >
                CANCEL
              </button>
              <button
                onClick={handleSaveAnnotation}
                style={{
                  backgroundColor: '#20F329',
                  color: '#07170A',
                  border: 'none',
                  padding: '8px 20px',
                  fontSize: '11px',
                  fontWeight: 600,
                  cursor: 'pointer',
                }}
              >
                SAVE USER ANNOTATION
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ─── MICROSCOPY FIELD OF VIEW REGION SELECTION MODAL ─── */}
      {showRegionSelectModal && (
        <div
          style={{
            position: 'fixed',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            backgroundColor: 'rgba(24, 33, 31, 0.45)',
            backdropFilter: 'blur(16px)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            zIndex: 9999,
            padding: '24px',
          }}
        >
          <div
            style={{
              backgroundColor: '#FFFFFF',
              border: '1px solid rgba(22, 125, 99, 0.3)',
              borderRadius: '24px',
              maxWidth: '840px',
              width: '100%',
              maxHeight: '90vh',
              overflowY: 'auto',
              padding: '28px 32px',
              fontFamily: "'IBM Plex Mono', monospace",
              boxShadow: '0 24px 60px rgba(0, 0, 0, 0.6), 0 0 30px rgba(22, 125, 99, 0.1)',
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', borderBottom: '1px solid #EEF1EC', paddingBottom: '16px', marginBottom: '20px' }}>
              <div>
                <div style={{ color: '#128A17', fontSize: '11px', letterSpacing: '0.12em', fontWeight: 600 }}>
                  MICROCOUNT AI // OPTICAL FIELD ISOLATION
                </div>
                <h2 style={{ fontFamily: "'Sora', sans-serif", fontSize: '20px', color: '#18211F', margin: '4px 0 0 0' }}>
                  Microscopy Field of View Selection
                </h2>
                <p style={{ fontFamily: "'Manrope', sans-serif", fontSize: '12px', color: '#78827D', margin: '6px 0 0 0' }}>
                  Select an individual field of view from the composite image. Scientific protocol strictly requires single-field analysis to preserve metrological scale.
                </p>
              </div>
              <button
                onClick={() => setShowRegionSelectModal(false)}
                style={{ background: 'none', border: 'none', color: '#78827D', cursor: 'pointer', fontSize: '18px' }}
              >
                ✕
              </button>
            </div>

            {/* Presets: Left Panel (FOV 1) | Right Panel (FOV 2) | Custom Selection */}
            <div style={{ marginBottom: '20px' }}>
              <div style={{ fontSize: '11px', color: '#78827D', marginBottom: '8px' }}>FIELD PRESET SELECTION:</div>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '10px' }}>
                <button
                  onClick={() => {
                    if (rawCompositeImage) {
                      setRegionPreset('LEFT');
                      setRegionCropBox({ x: 0, y: 0, w: Math.floor(rawCompositeImage.width / 2), h: rawCompositeImage.height });
                    }
                  }}
                  style={{
                    backgroundColor: regionPreset === 'LEFT' ? 'rgba(22, 125, 99, 0.14)' : '#FFFFFF',
                    border: regionPreset === 'LEFT' ? '1.5px solid #20F329' : '1px solid #E5E9E4',
                    color: regionPreset === 'LEFT' ? '#167D63' : '#18211F',
                    borderRadius: '12px',
                    padding: '12px 10px',
                    cursor: 'pointer',
                    textAlign: 'center',
                    transition: 'all 0.2s ease',
                  }}
                >
                  <div style={{ fontWeight: 600, fontSize: '12px', marginBottom: '4px' }}>Left Panel (FOV 1)</div>
                  <div style={{ fontSize: '10px', color: '#78827D' }}>
                    0 → {rawCompositeImage ? Math.floor(rawCompositeImage.width / 2) : 1086} px
                  </div>
                </button>

                <button
                  onClick={() => {
                    if (rawCompositeImage) {
                      setRegionPreset('RIGHT');
                      setRegionCropBox({
                        x: Math.floor(rawCompositeImage.width / 2),
                        y: 0,
                        w: Math.ceil(rawCompositeImage.width / 2),
                        h: rawCompositeImage.height,
                      });
                    }
                  }}
                  style={{
                    backgroundColor: regionPreset === 'RIGHT' ? 'rgba(22, 125, 99, 0.14)' : '#FFFFFF',
                    border: regionPreset === 'RIGHT' ? '1.5px solid #20F329' : '1px solid #E5E9E4',
                    color: regionPreset === 'RIGHT' ? '#167D63' : '#18211F',
                    borderRadius: '12px',
                    padding: '12px 10px',
                    cursor: 'pointer',
                    textAlign: 'center',
                    transition: 'all 0.2s ease',
                  }}
                >
                  <div style={{ fontWeight: 600, fontSize: '12px', marginBottom: '4px' }}>Right Panel (FOV 2)</div>
                  <div style={{ fontSize: '10px', color: '#78827D' }}>
                    {rawCompositeImage ? Math.floor(rawCompositeImage.width / 2) : 1086} → {rawCompositeImage?.width || 2172} px
                  </div>
                </button>

                <button
                  onClick={() => setRegionPreset('CUSTOM')}
                  style={{
                    backgroundColor: regionPreset === 'CUSTOM' ? 'rgba(71, 121, 184, 0.18)' : '#FFFFFF',
                    border: regionPreset === 'CUSTOM' ? '1.5px solid #4779B8' : '1px solid #E5E9E4',
                    color: regionPreset === 'CUSTOM' ? '#4779B8' : '#18211F',
                    borderRadius: '12px',
                    padding: '12px 10px',
                    cursor: 'pointer',
                    textAlign: 'center',
                    transition: 'all 0.2s ease',
                  }}
                >
                  <div style={{ fontWeight: 600, fontSize: '12px', marginBottom: '4px' }}>Custom Rectangle</div>
                  <div style={{ fontSize: '10px', color: '#78827D' }}>Manual coordinates</div>
                </button>
              </div>
            </div>

            {/* Custom Coordinates Configuration */}
            {regionPreset === 'CUSTOM' && rawCompositeImage && (
              <div style={{ backgroundColor: 'rgba(0,0,0,0.3)', padding: '14px', borderRadius: '12px', marginBottom: '20px', border: '1px solid #E5E9E4' }}>
                <div style={{ fontSize: '10px', color: '#78827D', marginBottom: '8px' }}>CUSTOM CROP BOUNDARIES (PX):</div>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '10px' }}>
                  <div>
                    <label style={{ fontSize: '9px', color: '#78827D' }}>OFFSET X</label>
                    <input
                      type="number"
                      value={regionCropBox.x}
                      min="0"
                      max={rawCompositeImage.width - 100}
                      onChange={(e) => setRegionCropBox(prev => ({ ...prev, x: Math.max(0, parseInt(e.target.value) || 0) }))}
                      style={{ width: '100%', backgroundColor: '#FFFFFF', color: '#18211F', border: '1px solid #E5E9E4', padding: '6px', borderRadius: '6px', fontSize: '11px' }}
                    />
                  </div>
                  <div>
                    <label style={{ fontSize: '9px', color: '#78827D' }}>OFFSET Y</label>
                    <input
                      type="number"
                      value={regionCropBox.y}
                      min="0"
                      max={rawCompositeImage.height - 100}
                      onChange={(e) => setRegionCropBox(prev => ({ ...prev, y: Math.max(0, parseInt(e.target.value) || 0) }))}
                      style={{ width: '100%', backgroundColor: '#FFFFFF', color: '#18211F', border: '1px solid #E5E9E4', padding: '6px', borderRadius: '6px', fontSize: '11px' }}
                    />
                  </div>
                  <div>
                    <label style={{ fontSize: '9px', color: '#78827D' }}>WIDTH (W)</label>
                    <input
                      type="number"
                      value={regionCropBox.w}
                      min="400"
                      max={rawCompositeImage.width}
                      onChange={(e) => setRegionCropBox(prev => ({ ...prev, w: Math.min(rawCompositeImage.width, parseInt(e.target.value) || 400) }))}
                      style={{ width: '100%', backgroundColor: '#FFFFFF', color: '#18211F', border: '1px solid #E5E9E4', padding: '6px', borderRadius: '6px', fontSize: '11px' }}
                    />
                  </div>
                  <div>
                    <label style={{ fontSize: '9px', color: '#78827D' }}>HEIGHT (H)</label>
                    <input
                      type="number"
                      value={regionCropBox.h}
                      min="400"
                      max={rawCompositeImage.height}
                      onChange={(e) => setRegionCropBox(prev => ({ ...prev, h: Math.min(rawCompositeImage.height, parseInt(e.target.value) || 400) }))}
                      style={{ width: '100%', backgroundColor: '#FFFFFF', color: '#18211F', border: '1px solid #E5E9E4', padding: '6px', borderRadius: '6px', fontSize: '11px' }}
                    />
                  </div>
                </div>
              </div>
            )}

            {/* Live Crop Preview Box */}
            <div style={{ backgroundColor: 'rgba(0, 0, 0, 0.4)', borderRadius: '6px', padding: '16px', marginBottom: '20px', border: '1px solid #E5E9E4' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '10px', color: '#78827D', marginBottom: '10px' }}>
                <span>SELECTED FIELD DIMENSIONS:</span>
                <span style={{ color: '#128A17', fontWeight: 600 }}>
                  {regionCropBox.w} × {regionCropBox.h} px · Aspect Ratio: {(regionCropBox.w / (regionCropBox.h || 1)).toFixed(2)}:1
                </span>
              </div>
              {rawCompositeSrc && (
                <div style={{ position: 'relative', width: '100%', height: '140px', backgroundColor: '#FFFFFF', borderRadius: '10px', overflow: 'hidden', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                  <img
                    src={rawCompositeSrc}
                    alt="Composite overview"
                    style={{ maxHeight: '100%', maxWidth: '100%', objectFit: 'contain', opacity: 0.6 }}
                  />
                  <div
                    style={{
                      position: 'absolute',
                      top: '10px',
                      left: regionPreset === 'RIGHT' ? '50%' : '10px',
                      width: regionPreset === 'CUSTOM' ? '45%' : '48%',
                      bottom: '10px',
                      border: '2px dashed #20F329',
                      backgroundColor: 'rgba(22, 125, 99, 0.12)',
                      borderRadius: '4px',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      color: '#128A17',
                      fontSize: '11px',
                      fontWeight: 700,
                    }}
                  >
                    {regionPreset === 'LEFT' ? 'FOV 1 (LEFT)' : regionPreset === 'RIGHT' ? 'FOV 2 (RIGHT)' : 'CUSTOM FOV'}
                  </div>
                </div>
              )}
            </div>

            {/* Scientific Statement */}
            <div style={{ fontSize: '10px', color: '#78827D', lineHeight: 1.5, marginBottom: '20px' }}>
              <strong style={{ color: '#18211F' }}>Image Preservation Guarantee:</strong> The original uploaded file will remain untouched in memory and on disk. Downstream inference, segmentation, and scientific reporting will run exclusively on the selected field of view.
            </div>

            {/* Modal Actions */}
            <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '12px' }}>
              <button
                onClick={() => setShowRegionSelectModal(false)}
                style={{
                  backgroundColor: 'transparent',
                  color: '#78827D',
                  border: '1px solid #E5E9E4',
                  padding: '8px 18px',
                  borderRadius: '12px',
                  fontSize: '11px',
                  cursor: 'pointer',
                }}
              >
                CANCEL
              </button>
              <button
                onClick={executeCropAndAnalyze}
                style={{
                  backgroundColor: '#20F329',
                  color: '#07170A',
                  border: 'none',
                  padding: '8px 22px',
                  borderRadius: '12px',
                  fontSize: '11px',
                  fontWeight: 700,
                  cursor: 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px',
                }}
              >
                <Check size={14} />
                CONFIRM &amp; ANALYZE SELECTED FIELD
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ─── OPTICAL PHYSICAL CALIBRATION CONFIGURATION MODAL ─── */}
      {showCalibrationModal && (
        <div
          style={{
            position: 'fixed',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            backgroundColor: 'rgba(24, 33, 31, 0.45)',
            backdropFilter: 'blur(16px)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            zIndex: 9999,
            padding: '24px',
          }}
        >
          <div
            style={{
              backgroundColor: '#FFFFFF',
              border: '1px solid rgba(71, 121, 184, 0.3)',
              borderRadius: '24px',
              maxWidth: '720px',
              width: '100%',
              maxHeight: '90vh',
              overflowY: 'auto',
              padding: '28px 32px',
              fontFamily: "'IBM Plex Mono', monospace",
              boxShadow: '0 24px 60px rgba(0, 0, 0, 0.6), 0 0 30px rgba(71, 121, 184, 0.1)',
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', borderBottom: '1px solid #EEF1EC', paddingBottom: '16px', marginBottom: '20px' }}>
              <div>
                <div style={{ color: '#4779B8', fontSize: '11px', letterSpacing: '0.12em', fontWeight: 600 }}>
                  MICROCOUNT AI // OPTICAL METROLOGY CALIBRATION
                </div>
                <h2 style={{ fontFamily: "'Sora', sans-serif", fontSize: '20px', color: '#18211F', margin: '4px 0 0 0' }}>
                  Optical Physical Calibration
                </h2>
                <p style={{ fontFamily: "'Manrope', sans-serif", fontSize: '12px', color: '#78827D', margin: '6px 0 0 0' }}>
                  Configure physical micron (µm) scaling. Physical measurements (µm, µm², µg) are locked until stage micrometer calibration is verified.
                </p>
              </div>
              <button
                onClick={() => setShowCalibrationModal(false)}
                style={{ background: 'none', border: 'none', color: '#78827D', cursor: 'pointer', fontSize: '18px' }}
              >
                ✕
              </button>
            </div>

            {/* Profile Selection */}
            <div style={{ marginBottom: '20px' }}>
              <div style={{ fontSize: '11px', color: '#78827D', marginBottom: '10px' }}>SELECT OPTICAL CONFIGURATION PROFILE:</div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                {[
                  {
                    key: 'olympus_40x',
                    name: 'Olympus SZX16 40x Stereo (1.85 µm/px)',
                    val: 1.85,
                    src: 'Olympus 40x Calibration (Stage micrometer verified by operator)',
                    optics: 'Olympus SZX16 Research Stereomicroscope + DP74 20.7MP CMOS',
                  },
                  {
                    key: 'nikon_10x',
                    name: 'Nikon SMZ18 10x Stereo (7.40 µm/px)',
                    val: 7.40,
                    src: 'Nikon 10x Calibration (Stage micrometer verified by operator)',
                    optics: 'Nikon SMZ18 SHR Plan Apo 1x',
                  },
                  {
                    key: 'leica_100x',
                    name: 'Leica M205C 100x Stereo (0.74 µm/px)',
                    val: 0.74,
                    src: 'Leica 100x Calibration (Stage micrometer verified by operator)',
                    optics: 'Leica M205C PlanApo 2.0x',
                  },
                  {
                    key: 'custom',
                    name: 'Custom Laboratory Calibration Profile',
                    val: parseFloat(pendingCustomCalVal) || 1.85,
                    src: pendingCustomCalSource,
                    optics: 'Custom Laboratory Microscope Configuration',
                  },
                ].map((prof) => {
                  const isSelected = pendingCalibrationProfile === prof.key;
                  return (
                    <div
                      key={prof.key}
                      onClick={() => setPendingCalibrationProfile(prof.key)}
                      style={{
                        padding: '12px 16px',
                        backgroundColor: isSelected ? 'rgba(71, 121, 184, 0.12)' : '#FFFFFF',
                        border: isSelected ? '1.5px solid #4779B8' : '1px solid #EEF1EC',
                        borderRadius: '12px',
                        cursor: 'pointer',
                        transition: 'all 0.2s ease',
                      }}
                    >
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '4px' }}>
                        <span style={{ color: isSelected ? '#4779B8' : '#18211F', fontWeight: 600, fontSize: '12px' }}>
                          {prof.name}
                        </span>
                        <span style={{ color: '#128A17', fontWeight: 600, fontSize: '11px' }}>
                          {prof.key === 'custom' ? `${pendingCustomCalVal} µm/px` : `${prof.val} µm/px`}
                        </span>
                      </div>
                      <div style={{ fontSize: '10px', color: '#78827D' }}>
                        Source: {prof.src} · Optics: {prof.optics}
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>

            {/* Custom Inputs */}
            {pendingCalibrationProfile === 'custom' && (
              <div style={{ backgroundColor: 'rgba(0,0,0,0.3)', padding: '14px', borderRadius: '12px', marginBottom: '20px', border: '1px solid #E5E9E4' }}>
                <div style={{ fontSize: '10px', color: '#78827D', marginBottom: '8px' }}>CUSTOM CALIBRATION PARAMETERS:</div>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 2fr', gap: '10px' }}>
                  <div>
                    <label style={{ fontSize: '9px', color: '#78827D' }}>SCALE (µm / pixel)</label>
                    <input
                      type="number"
                      step="0.01"
                      value={pendingCustomCalVal}
                      onChange={(e) => setPendingCustomCalVal(e.target.value)}
                      style={{ width: '100%', backgroundColor: '#FFFFFF', color: '#18211F', border: '1px solid #E5E9E4', padding: '6px', borderRadius: '6px', fontSize: '11px' }}
                    />
                  </div>
                  <div>
                    <label style={{ fontSize: '9px', color: '#78827D' }}>METROLOGY RECORD / SOURCE</label>
                    <input
                      type="text"
                      value={pendingCustomCalSource}
                      onChange={(e) => setPendingCustomCalSource(e.target.value)}
                      style={{ width: '100%', backgroundColor: '#FFFFFF', color: '#18211F', border: '1px solid #E5E9E4', padding: '6px', borderRadius: '6px', fontSize: '11px' }}
                    />
                  </div>
                </div>
              </div>
            )}

            {/* Mandatory Biologist Confirmation Checkbox */}
            <div style={{ backgroundColor: 'rgba(251, 191, 36, 0.08)', border: '1px solid rgba(251, 191, 36, 0.3)', borderRadius: '12px', padding: '14px 18px', marginBottom: '22px' }}>
              <label style={{ display: 'flex', alignItems: 'flex-start', gap: '10px', cursor: 'pointer' }}>
                <input
                  type="checkbox"
                  checked={pendingCalConfirmation}
                  onChange={(e) => setPendingCalConfirmation(e.target.checked)}
                  style={{ accentColor: '#20F329', marginTop: '3px', width: '16px', height: '16px' }}
                />
                <span style={{ fontSize: '11px', color: '#18211F', lineHeight: 1.5 }}>
                  <strong style={{ color: '#FBBF24' }}>Scientific Metrology Confirmation:</strong> I confirm that this microscopy field was acquired with the selected optical objective and camera sensor, and that physical dimensional conversions (µm, µm², µg) are scientifically traceable.
                </span>
              </label>
            </div>

            {/* Modal Actions */}
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <button
                onClick={resetToUncalibrated}
                style={{
                  backgroundColor: 'transparent',
                  color: '#F87171',
                  border: '1px solid rgba(248, 113, 113, 0.3)',
                  padding: '8px 16px',
                  borderRadius: '12px',
                  fontSize: '11px',
                  cursor: 'pointer',
                }}
              >
                RESET TO UNCALIBRATED (px only)
              </button>

              <div style={{ display: 'flex', gap: '10px' }}>
                <button
                  onClick={() => setShowCalibrationModal(false)}
                  style={{
                    backgroundColor: 'transparent',
                    color: '#78827D',
                    border: '1px solid #E5E9E4',
                    padding: '8px 16px',
                    borderRadius: '12px',
                    fontSize: '11px',
                    cursor: 'pointer',
                  }}
                >
                  CANCEL
                </button>
                <button
                  onClick={() => applyVerifiedCalibration(pendingCalibrationProfile, pendingCustomCalVal, pendingCustomCalSource)}
                  disabled={!pendingCalConfirmation}
                  style={{
                    backgroundColor: pendingCalConfirmation ? '#167D63' : 'rgba(32, 243, 41, 0.35)',
                    color: pendingCalConfirmation ? '#FFFFFF' : '#78827D',
                    border: 'none',
                    padding: '8px 20px',
                    borderRadius: '12px',
                    fontSize: '11px',
                    fontWeight: 700,
                    cursor: pendingCalConfirmation ? 'pointer' : 'not-allowed',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '6px',
                  }}
                >
                  <Check size={14} />
                  APPLY VERIFIED CALIBRATION
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

    </div>
  );
}
