import re

with open("src/components/AiLab.jsx", "r", encoding="utf-8") as f:
    text = f.read()

# 1. Update recommendedConf in AVAILABLE_MODELS_DATA
text = text.replace("recommendedConf: '25%',\n    recommendedSize: '5 µm'", "recommendedConf: '5%',\n    recommendedSize: '5 µm'")
text = text.replace("recommendedConf: '20-25%',\n    recommendedSize: '2 µm'", "recommendedConf: '20% (Screening) / 5% (Research)',\n    recommendedSize: '2 µm'")

# 2. Update default confidenceThreshold from 25 to 5
text = text.replace("const [confidenceThreshold, setConfidenceThreshold] = useState(25);", "const [confidenceThreshold, setConfidenceThreshold] = useState(5);")

# 3. Add new UI states for accordion and advanced setup
state_anchor = "const [searchQuery, setSearchQuery] = useState('');"
new_states = """const [searchQuery, setSearchQuery] = useState('');
  const [showAdvancedSetup, setShowAdvancedSetup] = useState(false);
  const [expandedStepIndex, setExpandedStepIndex] = useState(null);
  const [inspectorOpen, setInspectorOpen] = useState({
    detection: true,
    model: false,
    calibration: false,
    particle: true,
    quality: false
  });"""
text = text.replace(state_anchor, new_states)

# 4. Update handleFeedback to handle 'uncertain' and record 'confirmed' status
old_feedback_else = """    } else {
      setFeedbackToast(`Particle ${particle.id} confirmed as verified ${particle.class}.`);
    }"""

new_feedback_else = """    } else if (action === 'uncertain') {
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
    }"""
text = text.replace(old_feedback_else, new_feedback_else)

with open("src/components/AiLab.jsx", "w", encoding="utf-8") as f:
    f.write(text)

print("State and handler updates applied successfully.")
