import os
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

DOC_PATH = "MICROCOUNT_AI_FINAL_ACADEMIC_SUBMISSION/MICROCOUNT_AI_LIVE_DEMONSTRATION_GUIDE.docx"
FIG_DIR = "MICROCOUNT_AI_FINAL_ACADEMIC_SUBMISSION/figures"

doc = Document()

# Standard margins
for s in doc.sections:
    s.top_margin = Inches(1.0)
    s.bottom_margin = Inches(1.0)
    s.left_margin = Inches(1.0)
    s.right_margin = Inches(1.0)

# Colors
C_DARK = RGBColor(15, 23, 42)
C_PRIMARY = RGBColor(5, 150, 105)
C_BLUE = RGBColor(37, 99, 235)
C_SLATE = RGBColor(51, 65, 85)
C_MUTED = RGBColor(100, 116, 139)

def clean_text(text):
    if text is None:
        return ""
    return "".join(c for c in str(text) if ord(c) >= 32 or c in "\t\n\r")

def add_header(title, level=1):
    h = doc.add_heading(clean_text(title), level=level)
    run = h.runs[0]
    if level == 1:
        run.font.size = Pt(17)
        run.font.bold = True
        run.font.color.rgb = C_DARK
        h.paragraph_format.space_before = Pt(18)
        h.paragraph_format.space_after = Pt(6)
    elif level == 2:
        run.font.size = Pt(13)
        run.font.bold = True
        run.font.color.rgb = C_PRIMARY
        h.paragraph_format.space_before = Pt(12)
        h.paragraph_format.space_after = Pt(4)
    elif level == 3:
        run.font.size = Pt(11)
        run.font.bold = True
        run.font.color.rgb = C_BLUE
        h.paragraph_format.space_before = Pt(8)
        h.paragraph_format.space_after = Pt(3)
    return h

def add_p(text, bold_prefix=None, italic=False):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_after = Pt(5)
    if bold_prefix:
        r_b = p.add_run(clean_text(bold_prefix))
        r_b.font.bold = True
        r_b.font.color.rgb = C_DARK
    r = p.add_run(clean_text(text))
    r.font.italic = italic
    r.font.size = Pt(10)
    r.font.color.rgb = C_SLATE
    return p

def add_box(text, title="DEMONSTRATOR TIP:"):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.right_indent = Inches(0.25)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    r_t = p.add_run(clean_text(title) + " ")
    r_t.font.bold = True
    r_t.font.size = Pt(9.5)
    r_t.font.color.rgb = C_PRIMARY
    r_b = p.add_run(clean_text(text))
    r_b.font.italic = True
    r_b.font.size = Pt(9.5)
    r_b.font.color.rgb = C_MUTED
    return p

# Title Section
p_top = doc.add_paragraph()
p_top.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_top.paragraph_format.space_before = Pt(12)
r0 = p_top.add_run("BIOLOGY FOR ENGINEERS — LIVE VIVA DEMONSTRATION PROTOCOL\n")
r0.font.size = Pt(11)
r0.font.bold = True
r0.font.color.rgb = C_PRIMARY

r1 = p_top.add_run("MICROCOUNT AI (v2.0.1)\n")
r1.font.size = Pt(22)
r1.font.bold = True
r1.font.color.rgb = C_DARK

r2 = p_top.add_run("Step-by-Step 5 to 7-Minute Live Demonstration Script & Technical Examiner Defense")
r2.font.size = Pt(12)
r2.font.italic = True
r2.font.color.rgb = C_BLUE

doc.add_paragraph().paragraph_format.space_after = Pt(12)

# SECTION 1
add_header("1. DEMONSTRATION PURPOSE & OBJECTIVES", level=1)
add_p("The purpose of this live demonstration protocol is to guide the student demonstrator through a confident, structured, 5-to-7-minute presentation of MICROCOUNT AI before university examiners and evaluation committee members.")
add_p("By following this exact protocol, the demonstrator showcases the complete end-to-end bioengineering capability: from real microscopy image ingestion and optical safeguard rejection, to deep learning inference, calibrated volumetric metrology, interactive particle inspection, and audit compliance export.")

add_box("Rehearse this script at least twice with a live stopwatch. Stick strictly to the demonstrated features and avoid opening source code editors unless an examiner specifically requests code verification.", title="TIMING DISCIPLINE:")

# SECTION 2
add_header("2. PRE-DEMONSTRATION SETUP & ENVIRONMENT AUDIT", level=1)
add_p("Execute the following environmental verification steps 15 minutes prior to entering the viva examination hall:")

add_p("1. Backend Daemon Verification: Ensure the FastAPI backend server is active on `http://127.0.0.1:8000`. Test via browser or curl: navigating to `http://127.0.0.1:8000/status` should return `{\"status\": \"healthy\", \"model\": \"microcount_yolo_real_v3_robust.pt\", \"device\": \"cpu\"}`.")
add_p("2. Frontend Development Server: Ensure Vite is running on `http://127.0.0.1:5173`. Open the URL in Google Chrome or Microsoft Edge in full-screen mode (Press F11).")
add_p("3. Test Image Staging Folder: Create a desktop folder named `MICROCOUNT_DEMO_SPECIMENS/` containing the four standard demonstration files:")
add_p("   • `01_Specimen_Fragments.jpg`: High-density irregular polymer fragments.")
add_p("   • `02_Specimen_Fibres.jpg`: Multi-class field containing synthetic textile fibres and packaging films.")
add_p("   • `03_Blur_Rejected.jpg`: Out-of-focus nylon specimen (`Nylon (11).jpg`) with low Laplacian variance.")
add_p("   • `04_Blank_Negative_Control.png`: Clean membrane filter to demonstrate zero-false-positive blank baseline.")
add_p("4. Display Resolution Check: Ensure display scaling is set to 100% or 125% so that the dual-viewport canvas and particle inspection tables render without awkward scrolling.")

# SECTION 3
add_header("3. MINUTE-BY-MINUTE LIVE DEMONSTRATION SCRIPT", level=1)

add_header("Minute 0:00 – 1:00: Introduction & The Bioengineering Problem", level=2)
add_p("Verbal Script to Recite:", bold_prefix="Spoken Introduction: ")
add_p("\"Respected examiners, microplastic contamination (<5 mm) represents one of the most critical environmental xenobiotic threats of our era, bioaccumulating across marine food webs and entering the human body. However, the standard analytical protocol—manual stereomicroscopy—is severely bottle-necked. Human operators suffer visual fatigue after 45 minutes, exhibit inter-observer counting variance up to 35%, and produce non-reproducible size estimates.\"")
add_p("\"To solve this biological engineering challenge, I present MICROCOUNT AI (v2.0.1)—a fully local, audit-compliant deep learning workstation that automates microscopic particle screening, morphological classification, and calibrated physical metrology in under two seconds per field of view.\"")
add_p("Action: Scroll down smoothly from the Hero landing page past the Science and Bioengineering sections, and click on 'Launch AI Lab' in the top navigation bar.")

add_header("Minute 1:00 – 2:30: Specimen Ingestion & Sub-Second Inference", level=2)
add_p("Verbal Script to Recite:", bold_prefix="Spoken Demonstration: ")
add_p("\"We are now in the AI Lab workstation. I will begin by uploading an authentic laboratory brightfield micrograph containing irregular polymer fragments (`01_Specimen_Fragments.jpg`).\"")
add_p("Action: Drag and drop or browse to select `01_Specimen_Fragments.jpg` into the upload zone.")
add_p("\"Notice the immediate processing speed. In under 400 milliseconds on standard CPU hardware, MICROCOUNT AI routes the image through its preprocessor, tiles the image into sliding windows, performs YOLO11 deep learning inference, and applies global Non-Maximum Suppression at IoU = 0.40.\"")
add_p("\"The result is instantly visible in our dual-viewport interface. On the canvas, every microplastic particle is segmented with color-coded bounding boxes according to its morphological taxon: green for Fragments and blue for Fibres. In the top metrics summary, the system immediately reports total particle tally, spatial density, and mean particle dimensions.\"")

add_header("Minute 2:30 – 3:45: Interactive Metrology & Particle Table", level=2)
add_p("Verbal Script to Recite:", bold_prefix="Spoken Demonstration: ")
add_p("\"Moving down to the Particle Inspection Table, every individual detected particle is cataloged with its unique ID, morphological class, detection confidence, length, width, and surface area.\"")
add_p("Action: Hover your mouse cursor over particle row #1 in the table.")
add_p("\"Notice that as I hover over Particle #1, the canvas immediately spotlights that specific particle with a glowing target ring. This allows researchers to verify individual particle detections instantly.\"")
add_p("\"Next, let us examine our calibrated physical metrology. In this micrograph, spatial calibration is active at 1.85 microns per pixel. Instead of assuming particles are spherical—which inflates volume by 300% to 800%—MICROCOUNT AI models each particle as a prolate spheroid rotated along its major axis ($V = \pi/6 \cdot L \cdot W^2$). Applying the empirical environmental polymer density of 1.05 g/cm³, our system computes realistic particle mass in micrograms.\"")
add_p("Action: Toggle the calibration checkbox or explain the safeguard.")
add_p("\"Importantly, if spatial calibration is unavailable, our scientific safeguard triggers: physical micron units are withheld, and the application strictly reports raw pixel coordinates to prevent invalid physical claims.\"")

add_header("Minute 3:45 – 5:00: Optical Safeguards & Blank Negative Control", level=2)
add_p("Verbal Script to Recite:", bold_prefix="Spoken Demonstration: ")
add_p("\"A critical engineering novelty of MICROCOUNT AI is that it actively prevents erroneous data from entering the scientific record through automated optical quality gates.\"")
add_p("Action: Upload the blurred specimen `03_Blur_Rejected.jpg` (`Nylon (11).jpg`).")
add_p("\"Notice what happens when I upload an out-of-focus micrograph. The system computes the Laplacian variance ($\sigma^2 = \text{Var}(\nabla^2 I)$). Because $\sigma^2$ is only 17.3—far below our threshold of 50.0—the system immediately rejects the image with an amber warning: 'REJECTED: Severe Optical Defocus'. This prevents blurred diffraction halos from artificially inflating measured particle diameters.\"")
add_p("Action: Upload the clean membrane `04_Blank_Negative_Control.png`.")
add_p("\"Now, I upload our Negative Control blank filter membrane. In compliance with GESAMP procedural blank protocols, the system detects exactly 0 particles (0 false positives), proving baseline stability and ensuring airborne laboratory fibres do not corrupt sample counts.\"")

add_header("Minute 5:00 – 6:00: Laboratory Compliance & Multi-Format Export", level=2)
add_p("Verbal Script to Recite:", bold_prefix="Spoken Demonstration: ")
add_p("\"Finally, we demonstrate laboratory compliance. In modern biotech and environmental testing laboratories, compliance with ISO 17025 is mandatory.\"")
add_p("Action: Click the 'Generate Report' or 'Export Report' button to open the full modal.")
add_p("\"MICROCOUNT AI compiles a comprehensive analytical certificate containing sample timestamps, operator identification, complete particle enumeration, morphological breakdowns, and hardware telemetry. Crucially, it displays the SHA-256 cryptographic hash of the frozen inference checkpoint (`099083f38e9e...`), guaranteeing absolute audit reproducibility.\"")
add_p("Action: Click 'Download JSON' or 'Download CSV' to show the immediate download.")
add_p("\"Data can be exported in one click to structured JSON for LIMS databases, CSV for statistical software like R and SPSS, or printed as a formal laboratory audit document.\"")

add_header("Minute 6:00 – 7:00: Scientific Boundaries & Viva Hand-Off", level=2)
add_p("Verbal Script to Recite:", bold_prefix="Spoken Conclusion: ")
add_p("\"To conclude, we emphasize academic honesty and scientific boundaries: MICROCOUNT AI is an optical morphological screening instrument, not a chemical spectrometer. While brightfield microscopy cannot distinguish polyethylene from polypropylene, MICROCOUNT AI accelerates the screening bottleneck by over 30-fold, and exports calibrated particle centroids ($x, y$ in $\mu\text{m}$) directly to guide motorized micro-FTIR and Raman spectrometers for final chemical confirmation.\"")
add_p("\"Thank you. The system is live, operational, and I invite your questions.\"")

# SECTION 4
add_header("4. CONTINGENCY & TROUBLESHOOTING PROTOCOLS", level=1)
add_p("Should unexpected hardware or networking glitches occur during the live viva examination, follow these immediate remedial steps:")

add_p("1. Port 8000 Conflict: If the backend fails to bind, check for orphaned python processes via terminal (`taskkill /F /IM python.exe`) and restart using `python backend/main.py`.")
add_p("2. Browser Cache Glitch: If Vite displays a cached or blank state, execute a hard refresh using `Ctrl + Shift + R` or `Ctrl + F5`.")
add_p("3. Network Interruption: Remember that MICROCOUNT AI has zero external internet dependencies. It operates 100% locally on localhost (`127.0.0.1`). Airplane mode can be maintained throughout the entire demonstration.")
add_p("4. Visual Backup Presentation: The complete slide deck `MICROCOUNT_AI_FINAL_PROJECT_PRESENTATION.pptx` contains high-resolution embedded screenshots of all four live audit scenarios. If projector HDMI cables malfunction, the presentation slides provide identical evidentiary support.")

doc.save(DOC_PATH)
print(f"Successfully generated Live Demonstration Guide at: {DOC_PATH}")
