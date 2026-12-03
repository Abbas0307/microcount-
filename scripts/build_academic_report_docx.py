import os
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

DOC_PATH = "MICROCOUNT_AI_FINAL_ACADEMIC_SUBMISSION/MICROCOUNT_AI_FINAL_ACADEMIC_PROJECT_REPORT.docx"
FIG_DIR = "MICROCOUNT_AI_FINAL_ACADEMIC_SUBMISSION/figures"

doc = Document()

# Set standard 1-inch margins
for section in doc.sections:
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)

# Colors
C_DARK = RGBColor(24, 33, 31)
C_EMERALD = RGBColor(22, 125, 99)
C_BLUE = RGBColor(71, 121, 184)
C_MUTED = RGBColor(87, 98, 94)

def set_cell_background(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hex_color)
    tcPr.append(shd)

def add_header(title, level=1):
    h = doc.add_heading(title, level=level)
    run = h.runs[0]
    if level == 1:
        run.font.size = Pt(18)
        run.font.bold = True
        run.font.color.rgb = C_DARK
        h.paragraph_format.space_before = Pt(20)
        h.paragraph_format.space_after = Pt(8)
    elif level == 2:
        run.font.size = Pt(14)
        run.font.bold = True
        run.font.color.rgb = C_EMERALD
        h.paragraph_format.space_before = Pt(14)
        h.paragraph_format.space_after = Pt(6)
    elif level == 3:
        run.font.size = Pt(12)
        run.font.bold = True
        run.font.color.rgb = C_BLUE
        h.paragraph_format.space_before = Pt(10)
        h.paragraph_format.space_after = Pt(4)
    return h

def add_p(text, bold_prefix=None, italic=False):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_after = Pt(6)
    if bold_prefix:
        r_b = p.add_run(bold_prefix)
        r_b.font.bold = True
        r_b.font.color.rgb = C_DARK
    r = p.add_run(text)
    r.font.italic = italic
    r.font.size = Pt(11)
    r.font.color.rgb = C_DARK
    return p

def add_callout(text, title="SCIENTIFIC NOTICE:"):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.4)
    p.paragraph_format.right_indent = Inches(0.4)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(10)
    
    r_t = p.add_run(title + " ")
    r_t.font.bold = True
    r_t.font.size = Pt(10)
    r_t.font.color.rgb = C_EMERALD
    
    r_b = p.add_run(text)
    r_b.font.italic = True
    r_b.font.size = Pt(10)
    r_b.font.color.rgb = C_DARK

def add_figure(img_rel_path, caption):
    full_path = os.path.join(FIG_DIR, img_rel_path)
    if os.path.exists(full_path):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(8)
        p_img.paragraph_format.space_after = Pt(4)
        doc.add_picture(full_path, width=Inches(5.8))
        
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_after = Pt(14)
        r_cap = p_cap.add_run(caption)
        r_cap.font.size = Pt(9.5)
        r_cap.font.italic = True
        r_cap.font.color.rgb = C_MUTED
    else:
        print(f"Warning: Figure not found at {full_path}")

print("Docx generator helper functions defined.")
