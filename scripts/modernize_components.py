import re, glob

# Map of specific color replacements for Liquid Glass (#20F329)
def modernize_liquid_glass(code: str) -> str:
    # 1. Old emerald hex replacements
    # Background badges/pills
    code = code.replace('#E8F5F1', 'rgba(32, 243, 41, 0.14)')
    code = code.replace('#A3D9C9', 'rgba(32, 243, 41, 0.35)')
    code = code.replace('#C2EADB', 'rgba(32, 243, 41, 0.45)')
    
    # Text colors: if it's text on light background, use crisp dark green #0F7414 or #128A17
    # For accents, borders, icons, dots, active states: use #20F329
    # Let's inspect where #167D63 appears and replace appropriately
    return code

print("Liquid glass modernization script ready")
