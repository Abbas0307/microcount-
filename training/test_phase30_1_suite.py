import os
import re
import glob
import subprocess
import pytest

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

def test_01_cpu_and_tag_imported_in_ailab():
    ailab_path = os.path.join("src", "components", "AiLab.jsx")
    assert os.path.exists(ailab_path)
    content = open(ailab_path, encoding="utf-8").read()
    
    # Verify Cpu and Tag are imported from lucide-react
    lucide_match = re.search(r'import\s*\{([^}]+)\}\s*from\s*[\'"]lucide-react[\'"]', content)
    assert lucide_match is not None, "lucide-react import statement not found in AiLab.jsx"
    imported_icons = [icon.strip() for icon in lucide_match.group(1).split(',')]
    
    assert "Cpu" in imported_icons, "Cpu icon is NOT imported from lucide-react in AiLab.jsx"
    assert "Tag" in imported_icons, "Tag icon is NOT imported from lucide-react in AiLab.jsx"

def test_02_all_frontend_jsx_tags_defined():
    HTML_TAGS = {
        'a', 'abbr', 'address', 'area', 'article', 'aside', 'audio', 'b', 'base', 'bdi', 'bdo', 'blockquote',
        'body', 'br', 'button', 'canvas', 'caption', 'cite', 'code', 'col', 'colgroup', 'data', 'datalist',
        'dd', 'del', 'details', 'dfn', 'dialog', 'div', 'dl', 'dt', 'em', 'embed', 'fieldset', 'figcaption',
        'figure', 'footer', 'form', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'head', 'header', 'hr', 'html', 'i',
        'iframe', 'img', 'input', 'ins', 'kbd', 'label', 'legend', 'li', 'link', 'main', 'map', 'mark', 'meta',
        'meter', 'nav', 'noscript', 'object', 'ol', 'optgroup', 'option', 'output', 'p', 'param', 'picture',
        'pre', 'progress', 'q', 'rb', 'rp', 'rt', 'rtc', 'ruby', 's', 'samp', 'script', 'section', 'select',
        'small', 'source', 'span', 'strong', 'style', 'sub', 'summary', 'sup', 'svg', 'table', 'tbody', 'td',
        'template', 'textarea', 'tfoot', 'th', 'thead', 'time', 'title', 'tr', 'track', 'u', 'ul', 'var',
        'video', 'wbr', 'polygon', 'path', 'circle', 'line', 'rect', 'polyline', 'text', 'ellipse', 'g',
        'defs', 'pattern', 'filter', 'feDropShadow', 'feGaussianBlur', 'feBlend', 'clipPath'
    }

    missing_tags = {}
    for filepath in sorted(glob.glob('src/**/*.jsx', recursive=True)):
        content = open(filepath, encoding='utf-8').read()
        imports = set()
        for m in re.finditer(r'import\s+(?:\{[^}]+\}|[^{;]+)\s+from\s+[\'"][^\'"]+[\'"]', content):
            imp_stmt = m.group(0)
            curlies = re.findall(r'\{([^}]+)\}', imp_stmt)
            for c in curlies:
                for item in c.split(','):
                    item = item.strip()
                    if ' as ' in item:
                        item = item.split(' as ')[1].strip()
                    if item:
                        imports.add(item)
            def_match = re.search(r'import\s+([A-Za-z0-9_]+)\s+from', imp_stmt)
            if def_match:
                imports.add(def_match.group(1))

        declarations = set()
        for m in re.finditer(r'(?:function|const|let|var|class)\s+([A-Za-z0-9_]+)', content):
            declarations.add(m.group(1))

        jsx_tags = set(re.findall(r'<([A-Z][A-Za-z0-9_]*)', content))
        missing = [tag for tag in jsx_tags if tag not in imports and tag not in declarations]
        if missing:
            missing_tags[filepath] = missing

    assert len(missing_tags) == 0, f"Found missing JSX tag definitions: {missing_tags}"

def test_03_live_ai_lab_dom_rendered_cleanly():
    import tempfile
    import shutil
    user_data = tempfile.mkdtemp()
    try:
        cmd = [
            CHROME,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            f"--user-data-dir={user_data}",
            "--dump-dom",
            "http://127.0.0.1:5173/#ai-lab-section"
        ]
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
        dom = res.stdout.decode('utf-8', errors='replace')
        
        assert "ReferenceError" not in dom, "DOM contains ReferenceError"
        assert "Workstation Component Recovered" not in dom, "DOM displays ErrorBoundary fallback"
        assert ("MICROCOUNT" in dom or "MicroCount" in dom), "DOM missing MicroCount brand name"
    finally:
        shutil.rmtree(user_data, ignore_errors=True)

def test_04_phase30_1_screenshots_captured():
    shots = [
        "PHASE30_1_01_AI_LAB_INITIAL.png",
        "PHASE30_1_02_AI_LAB_ANALYZED.png",
        "PHASE30_1_07_AI_LAB_RELOADED.png"
    ]
    for s in shots:
        p = os.path.join("screenshots", s)
        assert os.path.exists(p), f"Missing screenshot {p}"
        assert os.path.getsize(p) > 50000, f"Screenshot {p} too small ({os.path.getsize(p)} bytes)"
