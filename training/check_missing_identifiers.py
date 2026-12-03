import glob
import re
import os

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

for filepath in sorted(glob.glob('src/**/*.jsx', recursive=True)):
    content = open(filepath, encoding='utf-8').read()
    
    # Extract imports
    imports = set()
    for m in re.finditer(r'import\s+(?:{[^}]+}|[^{;]+)\s+from\s+[\'"][^\'"]+[\'"]', content):
        imp_stmt = m.group(0)
        # extract symbols inside { ... }
        curlies = re.findall(r'\{([^}]+)\}', imp_stmt)
        for c in curlies:
            for item in c.split(','):
                item = item.strip()
                if ' as ' in item:
                    item = item.split(' as ')[1].strip()
                if item:
                    imports.add(item)
        # extract default import
        def_match = re.search(r'import\s+([A-Za-z0-9_]+)\s+from', imp_stmt)
        if def_match:
            imports.add(def_match.group(1))

    # Extract declared components / functions / vars
    declarations = set()
    for m in re.finditer(r'(?:function|const|let|var|class)\s+([A-Za-z0-9_]+)', content):
        declarations.add(m.group(1))
        
    # Find all JSX tags <ComponentName
    jsx_tags = set(re.findall(r'<([A-Z][A-Za-z0-9_]*)', content))
    
    missing = []
    for tag in sorted(jsx_tags):
        if tag not in imports and tag not in declarations:
            missing.append(tag)
            
    if missing:
        print(f"FILE: {filepath}")
        print(f"  MISSING JSX TAG DEFINITIONS: {missing}")
    else:
        print(f"FILE: {filepath} -> All {len(jsx_tags)} JSX tags defined.")
