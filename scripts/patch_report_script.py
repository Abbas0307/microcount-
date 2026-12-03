import re

with open('scripts/generate_full_report.py', 'r', encoding='utf-8') as f:
    code = f.read()

# 1. Add clean_text
clean_func = """import re

def clean_text(text):
    if text is None:
        return ""
    # Strip XML-incompatible ASCII control chars
    return re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', str(text))

def add_header(title, level=1):
    h = doc.add_heading(clean_text(title), level=level)"""

code = code.replace("def add_header(title, level=1):\n    h = doc.add_heading(title, level=level)", clean_func)
code = code.replace("r = p.add_run(text)", "r = p.add_run(clean_text(text))")
code = code.replace("r_b = p.add_run(bold_prefix)", "r_b = p.add_run(clean_text(bold_prefix))")
code = code.replace('r_t = p.add_run(title + " ")', 'r_t = p.add_run(clean_text(title) + " ")')

# Also fix the raw strings or \frac / \sigma / etc. in source
# Replace \frac with \\frac, \sigma with \\sigma, etc.
code = code.replace(r"\frac", r"\\frac")
code = code.replace(r"\sigma", r"\\sigma")
code = code.replace(r"\rho", r"\\rho")
code = code.replace(r"\mu", r"\\mu")
code = code.replace(r"\times", r"\\times")
code = code.replace(r"\approx", r"\\approx")
code = code.replace(r"\ge", r"\\ge")
code = code.replace(r"\le", r"\\le")

with open('scripts/generate_full_report.py', 'w', encoding='utf-8') as f:
    f.write(code)

print("Patch applied successfully.")
