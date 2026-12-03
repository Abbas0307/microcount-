with open('src/components/SectionAnalytics.jsx', 'r', encoding='utf-8') as f:
    text = f.read().replace('\r\n', '\n')

old_snippet = """            background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.86) 0%, rgba(255, 255, 255, 0.68) 100%)',
            backdropFilter: 'blur(18px) saturate(160%)',
            WebkitBackdropFilter: 'blur(18px) saturate(160%)',
            border: '1px solid rgba(255, 255, 255, 0.85)',
            boxShadow: '0 8px 32px 0 rgba(10, 30, 15, 0.05), inset 0 1px 1px 0 rgba(255, 255, 255, 0.95)',
            borderRadius: '14px',
            borderLeft: '3px solid #20F329',
            borderRadius: '6px',
            marginBottom: '40px',
            fontFamily: "'IBM Plex Mono', monospace",
            fontSize: '11px',
            boxShadow: '0 1px 3px rgba(25, 45, 35, 0.03)',"""

new_snippet = """            background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.86) 0%, rgba(255, 255, 255, 0.68) 100%)',
            backdropFilter: 'blur(18px) saturate(160%)',
            WebkitBackdropFilter: 'blur(18px) saturate(160%)',
            border: '1px solid rgba(255, 255, 255, 0.85)',
            borderLeft: '4px solid #20F329',
            boxShadow: '0 8px 32px 0 rgba(10, 30, 15, 0.05), inset 0 1px 1px 0 rgba(255, 255, 255, 0.95)',
            borderRadius: '12px',
            marginBottom: '40px',
            fontFamily: "'IBM Plex Mono', monospace",
            fontSize: '11px',"""

assert old_snippet in text, 'old_snippet not found'
text = text.replace(old_snippet, new_snippet)

with open('src/components/SectionAnalytics.jsx', 'w', encoding='utf-8') as f:
    f.write(text)
print('Cleaned SectionAnalytics.jsx successfully')
