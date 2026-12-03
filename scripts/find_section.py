with open('src/components/AiLab.jsx', 'r', encoding='utf-8') as f:
    text = f.read()

idx = text.find('ai-lab-section')
print('ai-lab-section at line:', text[:idx].count('\n') + 1)
