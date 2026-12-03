import re

with open('src/components/AiLab.jsx', 'r', encoding='utf-8') as f:
    text = f.read().replace('\r\n', '\n')

# Clean duplicate color line
text = text.replace("color: confidenceThreshold === 5 ? '#FFFFFF' : '#18211F',\n", "")
text = text.replace("color: confidenceThreshold === 20 ? '#FFFFFF' : '#18211F',\n", "")
text = text.replace("color: confidenceThreshold === 50 ? '#FFFFFF' : '#18211F',\n", "")

with open('src/components/AiLab.jsx', 'w', encoding='utf-8') as f:
    f.write(text)

print("Cleaned duplicate color keys in AiLab.jsx")
