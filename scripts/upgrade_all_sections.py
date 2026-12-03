import glob

components = [
    'src/components/Hero.jsx',
    'src/components/Footer.jsx',
    'src/components/SectionScience.jsx',
    'src/components/SectionSpecimens.jsx',
    'src/components/SectionWorkflow.jsx',
    'src/components/SectionAnalytics.jsx',
    'src/components/SectionAbout.jsx',
    'src/components/HeroScene.jsx',
    'src/components/ErrorBoundary.jsx'
]

for p in components:
    with open(p, 'r', encoding='utf-8') as f:
        text = f.read().replace('\r\n', '\n')
    
    # Replace old light emerald backgrounds
    text = text.replace("'#E8F5F1'", "'rgba(32, 243, 41, 0.15)'")
    text = text.replace('"#E8F5F1"', '"rgba(32, 243, 41, 0.15)"')
    text = text.replace('#A3D9C9', 'rgba(32, 243, 41, 0.35)')
    text = text.replace('#C2EADB', 'rgba(32, 243, 41, 0.45)')

    # Replace borders with neon green #20F329
    text = text.replace("'1px solid #167D63'", "'1px solid #20F329'")
    text = text.replace("'1.5px solid #167D63'", "'1.5px solid #20F329'")
    text = text.replace("'2px solid #167D63'", "'2px solid #20F329'")
    text = text.replace("'3px solid #167D63'", "'3px solid #20F329'")

    # Background accents
    text = text.replace("backgroundColor: '#167D63'", "backgroundColor: '#20F329'")
    text = text.replace("background: '#167D63'", "background: '#20F329'")

    # Text colors: readable dark electric green #128A17 on light backgrounds
    text = text.replace("color: '#167D63'", "color: '#128A17'")
    text = text.replace("color: \"#167D63\"", "color: \"#128A17\"")
    text = text.replace("color=\"#167D63\"", "color=\"#128A17\"")

    # Liquid glass card upgrades where standard white cards are defined
    text = text.replace("backgroundColor: '#FFFFFF',\n            border: '1px solid #E5E9E4'",
                        "backgroundColor: 'rgba(255, 255, 255, 0.82)',\n            backdropFilter: 'blur(16px)',\n            WebkitBackdropFilter: 'blur(16px)',\n            border: '1px solid rgba(255, 255, 255, 0.7)'")

    with open(p, 'w', encoding='utf-8') as f:
        f.write(text)
    print(f'Upgraded {p} to Liquid Glass and #20F329')
