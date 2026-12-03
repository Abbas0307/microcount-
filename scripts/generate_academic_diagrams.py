import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

os.makedirs('MICROCOUNT_AI_FINAL_ACADEMIC_SUBMISSION/figures', exist_ok=True)
OUT_DIR = 'MICROCOUNT_AI_FINAL_ACADEMIC_SUBMISSION/figures'

# Style constants (Phase 27 Laboratory Palette)
COLOR_EMERALD = '#167D63'
COLOR_BLUE = '#4779B8'
COLOR_AMBER = '#D69A36'
COLOR_RED = '#C94B4B'
COLOR_DARK = '#18211F'
COLOR_MUTED = '#57625E'
COLOR_SURFACE = '#F5F6F2'
COLOR_CARD = '#FFFFFF'
COLOR_BORDER = '#E5E9E4'

# Set default font family
plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['font.family'] = 'sans-serif'

# ==============================================================================
# Diagram 1: Overall System Architecture
# ==============================================================================
def make_diagram1():
    fig, ax = plt.subplots(figsize=(12, 7), dpi=300)
    fig.patch.set_facecolor('#FFFFFF')
    ax.set_facecolor('#FFFFFF')
    ax.axis('off')

    # Title
    ax.text(6, 6.7, "MICROCOUNT AI — System Architecture", ha='center', va='center',
            fontsize=16, fontweight='bold', color=COLOR_DARK)
    ax.text(6, 6.35, "Full-Stack Biological Metrology Architecture (v2.0.1)", ha='center', va='center',
            fontsize=11, color=COLOR_MUTED)

    # 3 Layers: Frontend, API / Middleware, Deep Learning Core
    # Layer 1: Frontend Client
    r1 = patches.FancyBboxPatch((0.5, 3.8), 3.2, 2.1, boxstyle="round,pad=0.1",
                                edgecolor=COLOR_BORDER, facecolor='#FAFBF9', linewidth=1.5)
    ax.add_patch(r1)
    ax.text(2.1, 5.6, "FRONTEND WORKSTATION", ha='center', fontweight='bold', fontsize=11, color=COLOR_EMERALD)
    ax.text(2.1, 5.2, "React 18 & Vite SPA", ha='center', fontsize=9.5, fontweight='600', color=COLOR_DARK)
    features_fe = [
        "• AI Lab Interactive Canvas",
        "• Pan & Zoom Viewport (CSS/Canvas)",
        "• 4-Class Dynamic Overlays",
        "• Biologist Review (Accept/Reject)",
        "• Multi-format Export (CSV, COCO, PDF)",
        "• Phase 27 Scientific Light Theme"
    ]
    for i, line in enumerate(features_fe):
        ax.text(0.7, 4.8 - i * 0.18, line, fontsize=8.5, color=COLOR_DARK)

    # Arrow 1: HTTP / REST
    ax.annotate("", xy=(4.3, 4.85), xytext=(3.7, 4.85),
                arrowprops=dict(arrowstyle="->", lw=2, color=COLOR_BLUE))
    ax.text(4.0, 5.05, "REST API\n(JSON/Multipart)", ha='center', va='center', fontsize=7.5, color=COLOR_MUTED)

    # Layer 2: FastAPI Backend Engine
    r2 = patches.FancyBboxPatch((4.3, 3.6), 3.4, 2.3, boxstyle="round,pad=0.1",
                                edgecolor=COLOR_BORDER, facecolor='#FAFBF9', linewidth=1.5)
    ax.add_patch(r2)
    ax.text(6.0, 5.6, "APPLICATION SERVER", ha='center', fontweight='bold', fontsize=11, color=COLOR_BLUE)
    ax.text(6.0, 5.2, "FastAPI Backend (Python 3.14)", ha='center', fontsize=9.5, fontweight='600', color=COLOR_DARK)
    features_be = [
        "• POST /api/analyze (7-Step Pipeline)",
        "• Preprocessor Quality Gate (Focus/Blur)",
        "• Composite Image Safeguard Check",
        "• Sliding-Window Tiler (416x416)",
        "• Class-Agnostic Global NMS (IoU 0.40)",
        "• Spatial Metric Calibration (um/px)"
    ]
    for i, line in enumerate(features_be):
        ax.text(4.5, 4.8 - i * 0.18, line, fontsize=8.5, color=COLOR_DARK)

    # Arrow 2: Model Inference
    ax.annotate("", xy=(8.3, 4.85), xytext=(7.7, 4.85),
                arrowprops=dict(arrowstyle="->", lw=2, color=COLOR_EMERALD))
    ax.text(8.0, 5.05, "Inference\nTensor Stream", ha='center', va='center', fontsize=7.5, color=COLOR_MUTED)

    # Layer 3: AI Model Registry
    r3 = patches.FancyBboxPatch((8.3, 3.6), 3.2, 2.3, boxstyle="round,pad=0.1",
                                edgecolor=COLOR_BORDER, facecolor='#FAFBF9', linewidth=1.5)
    ax.add_patch(r3)
    ax.text(9.9, 5.6, "MODEL REGISTRY", ha='center', fontweight='bold', fontsize=11, color=COLOR_AMBER)
    ax.text(9.9, 5.2, "Multi-Model Deep Learning", ha='center', fontsize=9.5, fontweight='600', color=COLOR_DARK)
    features_ai = [
        "• Candidate v3 (Robust Real v3)",
        "  -> Lab Reference Standard (conf 0.05)",
        "• Candidate P2 (YOLO11n-P2 GPU)",
        "  -> High-Res Stride 4 Research Head",
        "• Model B (Hard Negative Mined)",
        "• Model A (Synthetic Pretraining Demo)"
    ]
    for i, line in enumerate(features_ai):
        ax.text(8.5, 4.8 - i * 0.18, line, fontsize=8, color=COLOR_DARK)

    # Lower Box: Scientific Metrology & Safety Bounds
    r_safe = patches.FancyBboxPatch((0.5, 0.8), 11.0, 2.2, boxstyle="round,pad=0.1",
                                    edgecolor=COLOR_EMERALD, facecolor='#E8F5F1', linewidth=1.2)
    ax.add_patch(r_safe)
    ax.text(6.0, 2.7, "SCIENTIFIC METROLOGY & BIOENGINEERING SAFEGUARDS", ha='center',
            fontweight='bold', fontsize=11, color=COLOR_EMERALD)
    
    col1 = [
        "1. Physical Spatial Calibration:",
        "   Length (um) = Length (px) * C",
        "   Area (um2) = Area (px2) * C^2",
        "   Fallback: Strictly reports px / px2 if uncalibrated."
    ]
    col2 = [
        "2. Prolate Spheroid Mass Model:",
        "   Vol (um3) = 4/3 * pi * (L/2) * (W/2)^2",
        "   Mass (ug) = Vol * 1.05 g/cm3 * 10^-6",
        "   Idealized ellipsoid prevents 10x spherical error."
    ]
    col3 = [
        "3. Optical Screening Disclaimer:",
        "   CV models screen morphology only.",
        "   Chemical polymer confirmation requires",
        "   FTIR / Raman spectroscopy per NOAA/ISO."
    ]
    for i, t in enumerate(col1): ax.text(0.8, 2.3 - i*0.35, t, fontsize=8.5, color=COLOR_DARK)
    for i, t in enumerate(col2): ax.text(4.4, 2.3 - i*0.35, t, fontsize=8.5, color=COLOR_DARK)
    for i, t in enumerate(col3): ax.text(8.0, 2.3 - i*0.35, t, fontsize=8.5, color=COLOR_DARK)

    ax.set_xlim(0, 12)
    ax.set_ylim(0.5, 7.2)
    plt.tight_layout()
    p = os.path.join(OUT_DIR, "diagram1_system_architecture.png")
    plt.savefig(p, facecolor=fig.get_facecolor(), edgecolor='none')
    plt.close()
    print("Saved:", p)

# ==============================================================================
# Diagram 2: 7-Step Image Analysis Pipeline
# ==============================================================================
def make_diagram2():
    fig, ax = plt.subplots(figsize=(13, 6), dpi=300)
    fig.patch.set_facecolor('#FFFFFF')
    ax.set_facecolor('#FFFFFF')
    ax.axis('off')

    ax.text(6.5, 5.4, "MICROCOUNT AI — 7-Step Image Analysis Pipeline", ha='center', va='center',
            fontsize=15, fontweight='bold', color=COLOR_DARK)
    ax.text(6.5, 5.05, "Automated Laboratory Microplastic Detection Workflow", ha='center', va='center',
            fontsize=10.5, color=COLOR_MUTED)

    steps = [
        ("Step 1", "IMAGE\nVALIDATION", "Resolution, blur,\nluminance check\n(Focus var >= 50)", COLOR_EMERALD),
        ("Step 2", "OPTICAL\nPREPROCESSING", "CLAHE contrast,\nnormalization,\nsafeguard check", COLOR_BLUE),
        ("Step 3", "PARTICLE\nDETECTION", "YOLOv8/11 Inference\n(Tiled patches\nconf >= 0.05)", COLOR_EMERALD),
        ("Step 4", "GLOBAL NMS\nMERGING", "Overlapping tile\nsuppression\n(IoU = 0.40)", COLOR_BLUE),
        ("Step 5", "MORPHOLOGY\nCLASSIFY", "4 Classes:\nFibre, Fragment,\nFilm, Pellet", COLOR_AMBER),
        ("Step 6", "CALIBRATED\nMETROLOGY", "Feret L, W, Area,\nProlate mass\n(um, um2, ug)", COLOR_EMERALD),
        ("Step 7", "AUDIT REPORT\nEXPORT", "CSV, COCO JSON,\nPNG Overlay,\nLaboratory Cert", COLOR_DARK)
    ]

    for i, (num, title, desc, col) in enumerate(steps):
        x = 0.6 + i * 1.7
        box = patches.FancyBboxPatch((x, 1.4), 1.45, 3.0, boxstyle="round,pad=0.08",
                                     edgecolor=col, facecolor='#FAFBF9', linewidth=1.5)
        ax.add_patch(box)
        
        # Header banner
        hdr = patches.Rectangle((x, 3.9), 1.45, 0.5, facecolor=col, edgecolor='none')
        ax.add_patch(hdr)
        ax.text(x + 0.725, 4.15, num, ha='center', va='center', fontsize=9, fontweight='bold', color='#FFFFFF')

        # Title & Desc
        ax.text(x + 0.725, 3.4, title, ha='center', va='center', fontsize=9, fontweight='bold', color=COLOR_DARK)
        ax.text(x + 0.725, 2.4, desc, ha='center', va='center', fontsize=8, color=COLOR_MUTED, linespacing=1.3)

        # Connector arrow
        if i < len(steps) - 1:
            ax.annotate("", xy=(x + 1.68, 2.9), xytext=(x + 1.45, 2.9),
                        arrowprops=dict(arrowstyle="->", lw=2, color=COLOR_EMERALD))

    # Bottom notes
    note_box = patches.FancyBboxPatch((0.6, 0.4), 11.6, 0.65, boxstyle="round,pad=0.05",
                                      edgecolor=COLOR_BORDER, facecolor='#F5F6F2', linewidth=1)
    ax.add_patch(note_box)
    ax.text(6.4, 0.725, "Quality Gate: If Step 1 detects severe optical blur (< 50) or Step 2 flags uncropped composite tiling, analysis is blocked with an alert.",
            ha='center', va='center', fontsize=8.5, color=COLOR_DARK, fontweight='500')

    ax.set_xlim(0, 13)
    ax.set_ylim(0.2, 5.8)
    plt.tight_layout()
    p = os.path.join(OUT_DIR, "diagram2_image_analysis_pipeline.png")
    plt.savefig(p, facecolor=fig.get_facecolor(), edgecolor='none')
    plt.close()
    print("Saved:", p)

# ==============================================================================
# Diagram 3: Frontend-Backend Communication
# ==============================================================================
def make_diagram3():
    fig, ax = plt.subplots(figsize=(11, 6), dpi=300)
    fig.patch.set_facecolor('#FFFFFF')
    ax.set_facecolor('#FFFFFF')
    ax.axis('off')

    ax.text(5.5, 5.4, "MICROCOUNT AI — Client-Server Interaction Workflow", ha='center', va='center',
            fontsize=15, fontweight='bold', color=COLOR_DARK)

    # Lifelines
    ax.text(2.0, 4.8, "Client: React 18 UI (Vite)", ha='center', fontweight='bold', fontsize=11, color=COLOR_EMERALD)
    ax.plot([2.0, 2.0], [0.8, 4.5], color=COLOR_BORDER, lw=2, linestyle='--')

    ax.text(9.0, 4.8, "Server: FastAPI Backend Daemon", ha='center', fontweight='bold', fontsize=11, color=COLOR_BLUE)
    ax.plot([9.0, 9.0], [0.8, 4.5], color=COLOR_BORDER, lw=2, linestyle='--')

    interactions = [
        (4.2, True, "1. Drag & drop image / select file", "Client event extracts File"),
        (3.6, True, "2. POST /api/analyze (multipart/form-data: image, model_id, conf=0.05)", "Calls FastAPI endpoint"),
        (3.0, False, "3. Return JSON: status, particles[], statistics, quality_metrics", "200 OK Response (180ms)"),
        (2.4, True, "4. Render overlays, metrics bar, 4-class cards (Fibre, Frag, Film, Pellet)", "Client canvas rendering"),
        (1.8, True, "5. Operator review: POST /api/feedback (action: confirm / reclassify / reject)", "Human-in-the-loop audit"),
        (1.2, False, "6. GET /api/annotations/export?format=coco OR export CSV / report", "Download certificate")
    ]

    for y, is_right, text, note in interactions:
        if is_right:
            ax.annotate("", xy=(8.9, y), xytext=(2.1, y), arrowprops=dict(arrowstyle="->", lw=1.8, color=COLOR_EMERALD))
            ax.text(5.5, y + 0.15, text, ha='center', fontsize=8.5, fontweight='600', color=COLOR_DARK)
        else:
            ax.annotate("", xy=(2.1, y), xytext=(8.9, y), arrowprops=dict(arrowstyle="->", lw=1.8, color=COLOR_BLUE))
            ax.text(5.5, y + 0.15, text, ha='center', fontsize=8.5, fontweight='600', color=COLOR_BLUE)

    ax.set_xlim(0, 11)
    ax.set_ylim(0.5, 5.8)
    plt.tight_layout()
    p = os.path.join(OUT_DIR, "diagram3_frontend_backend_flow.png")
    plt.savefig(p, facecolor=fig.get_facecolor(), edgecolor='none')
    plt.close()
    print("Saved:", p)

# ==============================================================================
# Diagram 5: Dataset Split & Anti-Leakage
# ==============================================================================
def make_diagram5():
    fig, ax = plt.subplots(figsize=(10, 5), dpi=300)
    fig.patch.set_facecolor('#FFFFFF')
    ax.set_facecolor('#FFFFFF')
    ax.axis('off')

    ax.text(5.0, 4.6, "MICROCOUNT AI — Dataset Partitioning & Anti-Leakage Hierarchy", ha='center',
            fontsize=14, fontweight='bold', color=COLOR_DARK)

    # Master Dataset Box
    m_box = patches.FancyBboxPatch((2.5, 3.4), 5.0, 0.8, boxstyle="round,pad=0.08",
                                   edgecolor=COLOR_DARK, facecolor='#FAFBF9', linewidth=1.5)
    ax.add_patch(m_box)
    ax.text(5.0, 3.8, "TOTAL VERIFIED DATASET", ha='center', fontweight='bold', fontsize=11, color=COLOR_DARK)
    ax.text(5.0, 3.55, "119 Environmental Microscopy Images  |  2,542 Ground-Truth Annotations",
            ha='center', fontsize=9, color=COLOR_MUTED)

    # Splits
    splits = [
        ("TRAINING SET", "84 Images\n1,819 Particles", "Used for model training\n& augmentation\n(SHA-256 verified)", COLOR_EMERALD, 0.6),
        ("VALIDATION SET", "21 Images\n68 Particles", "Used for hyperparameter\n& checkpoint auditing\n(SHA-256 verified)", COLOR_BLUE, 3.7),
        ("LOCKED TEST SET", "14 Images\n655 Particles", "Frozen independent test;\nZero parameter exposure\n(SHA-256 verified)", COLOR_AMBER, 6.8)
    ]

    for title, counts, desc, col, x in splits:
        ax.annotate("", xy=(x + 1.25, 2.7), xytext=(5.0, 3.4),
                    arrowprops=dict(arrowstyle="->", lw=1.5, color=col))
        s_box = patches.FancyBboxPatch((x, 0.8), 2.5, 1.8, boxstyle="round,pad=0.08",
                                       edgecolor=col, facecolor='#FAFBF9', linewidth=1.5)
        ax.add_patch(s_box)
        hdr = patches.Rectangle((x, 2.2), 2.5, 0.4, facecolor=col, edgecolor='none')
        ax.add_patch(hdr)
        ax.text(x + 1.25, 2.4, title, ha='center', va='center', fontweight='bold', fontsize=9, color='#FFFFFF')
        ax.text(x + 1.25, 1.8, counts, ha='center', va='center', fontweight='bold', fontsize=9.5, color=COLOR_DARK)
        ax.text(x + 1.25, 1.15, desc, ha='center', va='center', fontsize=8, color=COLOR_MUTED, linespacing=1.2)

    # Bottom Invariant Note
    ax.text(5.0, 0.35, "Anti-Leakage Guarantee: Zero image overlap across splits (Mutual disjointness verified by MD5/SHA-256 hashes).",
            ha='center', fontsize=8.5, color=COLOR_DARK, fontweight='600')

    ax.set_xlim(0, 10)
    ax.set_ylim(0.1, 5.0)
    plt.tight_layout()
    p = os.path.join(OUT_DIR, "diagram5_dataset_split_flow.png")
    plt.savefig(p, facecolor=fig.get_facecolor(), edgecolor='none')
    plt.close()
    print("Saved:", p)

# ==============================================================================
# Chart 1: Dataset Class Distribution
# ==============================================================================
def make_chart1():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5), dpi=300)
    fig.patch.set_facecolor('#FFFFFF')
    for ax in [ax1, ax2]:
        ax.set_facecolor('#FFFFFF')

    # Class distribution in Annotations
    classes = ['Fragment', 'Fibre', 'Film', 'Pellet']
    # Training: 1819 (Frag: 1682, Fibre: 55, Film: 42, Pellet: 40)
    # Total annotations: 2542 (Frag: 2379, Fibre: 67, Film: 47, Pellet: 49)
    counts = [2379, 67, 47, 49]
    colors = [COLOR_BLUE, COLOR_EMERALD, COLOR_AMBER, '#78827D']

    bars = ax1.bar(classes, counts, color=colors, width=0.55, edgecolor=COLOR_BORDER)
    ax1.set_title("Total Dataset Morphology Distribution (N = 2,542)", fontsize=11, fontweight='bold', color=COLOR_DARK, pad=12)
    ax1.set_ylabel("Ground Truth Annotations", fontsize=9.5, color=COLOR_MUTED)
    ax1.grid(axis='y', linestyle='--', alpha=0.3)
    ax1.spines['top'].set_visible(False)
    ax1.spines['right'].set_visible(False)

    for b in bars:
        h = b.get_height()
        ax1.text(b.get_x() + b.get_width()/2., h + 35, f"{h}", ha='center', va='bottom', fontsize=9, fontweight='bold', color=COLOR_DARK)

    # Pie chart showing heavy fragment dominance (real environmental reality)
    explode = (0.05, 0.15, 0.15, 0.15)
    ax2.pie(counts, labels=classes, autopct='%1.1f%%', startangle=30, colors=colors,
            explode=explode, textprops={'fontsize': 9, 'color': COLOR_DARK},
            wedgeprops={'edgecolor': '#FFFFFF', 'linewidth': 1.5})
    ax2.set_title("Morphology Proportions (%)", fontsize=11, fontweight='bold', color=COLOR_DARK, pad=12)

    plt.suptitle("MICROCOUNT AI — Ground Truth Class Imbalance Analysis", fontsize=13, fontweight='bold', color=COLOR_DARK, y=1.02)
    plt.tight_layout()
    p = os.path.join(OUT_DIR, "chart1_dataset_distribution.png")
    plt.savefig(p, facecolor=fig.get_facecolor(), edgecolor='none', bbox_inches='tight')
    plt.close()
    print("Saved:", p)

# ==============================================================================
# Chart 2: Model Performance Comparison (Locked Test)
# ==============================================================================
def make_chart2():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5), dpi=300)
    fig.patch.set_facecolor('#FFFFFF')
    for ax in [ax1, ax2]: ax.set_facecolor('#FFFFFF')

    models = ['Model A\n(Synthetic)', 'Candidate v3\n(Lab Standard)', 'Candidate P2\n(GPU High-Res)', 'Model B\n(Hard Neg)']
    precisions = [0.0, 63.64, 66.67, 16.17]
    recalls = [0.0, 3.21, 1.83, 35.42]

    x = np.arange(len(models))
    w = 0.35

    b1 = ax1.bar(x - w/2, precisions, w, label='Precision (%)', color=COLOR_EMERALD, edgecolor=COLOR_BORDER)
    b2 = ax1.bar(x + w/2, recalls, w, label='Recall (%)', color=COLOR_BLUE, edgecolor=COLOR_BORDER)

    ax1.set_title("Locked-Test Precision vs Recall (IoU 0.50, N = 655)", fontsize=11, fontweight='bold', color=COLOR_DARK, pad=12)
    ax1.set_xticks(x)
    ax1.set_xticklabels(models, fontsize=8.5)
    ax1.set_ylabel("Percentage (%)", fontsize=9.5, color=COLOR_MUTED)
    ax1.set_ylim(0, 80)
    ax1.legend(loc='upper right', frameon=False, fontsize=8.5)
    ax1.grid(axis='y', linestyle='--', alpha=0.3)
    ax1.spines['top'].set_visible(False)
    ax1.spines['right'].set_visible(False)

    for b in b1:
        h = b.get_height()
        if h > 0: ax1.text(b.get_x() + b.get_width()/2., h + 1.5, f"{h:.1f}%", ha='center', fontsize=8, fontweight='bold', color=COLOR_EMERALD)
    for b in b2:
        h = b.get_height()
        if h > 0: ax1.text(b.get_x() + b.get_width()/2., h + 1.5, f"{h:.1f}%", ha='center', fontsize=8, fontweight='bold', color=COLOR_BLUE)

    # MAE Counting Error
    maes = [46.79, 44.43, 45.50, 59.86]
    b3 = ax2.bar(models, maes, color=[COLOR_MUTED, COLOR_EMERALD, COLOR_BLUE, COLOR_AMBER], width=0.5, edgecolor=COLOR_BORDER)
    ax2.set_title("Counting Mean Absolute Error (MAE, Lower is Better)", fontsize=11, fontweight='bold', color=COLOR_DARK, pad=12)
    ax2.set_ylabel("Count Error (Particles/Field)", fontsize=9.5, color=COLOR_MUTED)
    ax2.set_ylim(0, 70)
    ax2.grid(axis='y', linestyle='--', alpha=0.3)
    ax2.spines['top'].set_visible(False)
    ax2.spines['right'].set_visible(False)

    for b in b3:
        h = b.get_height()
        ax2.text(b.get_x() + b.get_width()/2., h + 1.5, f"{h:.1f}", ha='center', fontsize=8.5, fontweight='bold', color=COLOR_DARK)

    plt.suptitle("MICROCOUNT AI — Independent Locked-Test Evaluation Comparison", fontsize=13, fontweight='bold', color=COLOR_DARK, y=1.02)
    plt.tight_layout()
    p = os.path.join(OUT_DIR, "chart2_model_performance_comparison.png")
    plt.savefig(p, facecolor=fig.get_facecolor(), edgecolor='none', bbox_inches='tight')
    plt.close()
    print("Saved:", p)

# ==============================================================================
# Chart 3: Particle Scale Distribution
# ==============================================================================
def make_chart3():
    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=300)
    fig.patch.set_facecolor('#FFFFFF')
    ax.set_facecolor('#FFFFFF')

    scales = ['Small (<32x32 px)\n< 1,024 px²', 'Medium (32-96 px)\n1,024 - 9,216 px²', 'Large (>96x96 px)\n> 9,216 px²']
    counts = [643, 12, 0]
    percentages = [98.17, 1.83, 0.0]
    colors = [COLOR_BLUE, COLOR_AMBER, COLOR_MUTED]

    bars = ax.bar(scales, counts, color=colors, width=0.5, edgecolor=COLOR_BORDER)
    ax.set_title("Locked-Test Particle Scale Distribution (N = 655)", fontsize=12, fontweight='bold', color=COLOR_DARK, pad=12)
    ax.set_ylabel("Ground Truth Particles", fontsize=9.5, color=COLOR_MUTED)
    ax.set_ylim(0, 750)
    ax.grid(axis='y', linestyle='--', alpha=0.3)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    for i, b in enumerate(bars):
        h = b.get_height()
        ax.text(b.get_x() + b.get_width()/2., h + 15, f"{h} ({percentages[i]:.1f}%)", ha='center', fontsize=9, fontweight='bold', color=COLOR_DARK)

    ax.text(1, 400, "98.2% of ground-truth test particles are ultra-small (< 15 µm)\napproaching the brightfield optical diffraction limit.",
            ha='center', fontsize=8.5, color=COLOR_MUTED, bbox=dict(boxstyle="round,pad=0.5", fc='#FAFBF9', ec=COLOR_BORDER))

    plt.tight_layout()
    p = os.path.join(OUT_DIR, "chart3_locked_test_scale.png")
    plt.savefig(p, facecolor=fig.get_facecolor(), edgecolor='none')
    plt.close()
    print("Saved:", p)

if __name__ == '__main__':
    make_diagram1()
    make_diagram2()
    make_diagram3()
    make_diagram5()
    make_chart1()
    make_chart2()
    make_chart3()
    print("All diagrams and charts generated successfully in figures/")
