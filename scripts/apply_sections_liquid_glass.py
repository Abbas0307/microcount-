import glob

components = [
    'src/components/Hero.jsx',
    'src/components/SectionScience.jsx',
    'src/components/SectionSpecimens.jsx',
    'src/components/SectionWorkflow.jsx',
    'src/components/SectionAnalytics.jsx',
    'src/components/SectionAbout.jsx',
    'src/components/Footer.jsx',
]

for p in components:
    with open(p, 'r', encoding='utf-8') as f:
        t = f.read().replace('\r\n', '\n')
    
    # 1. Section root backgrounds -> transparent so ambient mesh gradient diffuses through
    t = t.replace("backgroundColor: '#F5F6F2'", "background: 'transparent'")
    t = t.replace('backgroundColor: "#F5F6F2"', "background: 'transparent'")
    t = t.replace("background: '#F5F6F2'", "background: 'transparent'")

    # 2. Convert solid white cards to Liquid Glass cards
    # Pattern: backgroundColor: 'rgba(255, 255, 255, 0.82)', backdropFilter: 'blur(16px)', ...
    # Enhance to full multi-stop gradient with inset highlight and soft shadow
    t = t.replace(
        "backgroundColor: 'rgba(255, 255, 255, 0.82)',\n            backdropFilter: 'blur(16px)',\n            WebkitBackdropFilter: 'blur(16px)',\n            border: '1px solid rgba(255, 255, 255, 0.7)'",
        "background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.86) 0%, rgba(255, 255, 255, 0.68) 100%)',\n            backdropFilter: 'blur(18px) saturate(160%)',\n            WebkitBackdropFilter: 'blur(18px) saturate(160%)',\n            border: '1px solid rgba(255, 255, 255, 0.85)',\n            boxShadow: '0 8px 32px 0 rgba(10, 30, 15, 0.05), inset 0 1px 1px 0 rgba(255, 255, 255, 0.95)',\n            borderRadius: '14px'"
    )
    t = t.replace(
        "backgroundColor: '#FFFFFF',\n            border: '1px solid #E5E9E4'",
        "background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.86) 0%, rgba(255, 255, 255, 0.68) 100%)',\n            backdropFilter: 'blur(18px) saturate(160%)',\n            WebkitBackdropFilter: 'blur(18px) saturate(160%)',\n            border: '1px solid rgba(255, 255, 255, 0.85)',\n            boxShadow: '0 8px 32px 0 rgba(10, 30, 15, 0.05), inset 0 1px 1px 0 rgba(255, 255, 255, 0.95)',\n            borderRadius: '14px'"
    )
    t = t.replace(
        "background: '#FFFFFF',\n            border: '1px solid #E5E9E4'",
        "background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.86) 0%, rgba(255, 255, 255, 0.68) 100%)',\n            backdropFilter: 'blur(18px) saturate(160%)',\n            WebkitBackdropFilter: 'blur(18px) saturate(160%)',\n            border: '1px solid rgba(255, 255, 255, 0.85)',\n            boxShadow: '0 8px 32px 0 rgba(10, 30, 15, 0.05), inset 0 1px 1px 0 rgba(255, 255, 255, 0.95)',\n            borderRadius: '14px'"
    )

    # 3. Inner well backgrounds (e.g. stats, code boxes, tags)
    t = t.replace("backgroundColor: '#EEF1EC'", "background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.60) 0%, rgba(240, 246, 240, 0.45) 100%)', backdropFilter: 'blur(12px)'")
    t = t.replace("background: '#EEF1EC'", "background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.60) 0%, rgba(240, 246, 240, 0.45) 100%)', backdropFilter: 'blur(12px)'")

    with open(p, 'w', encoding='utf-8') as f:
        f.write(t)
    print(f"Transformed {p} to Liquid Glass")
