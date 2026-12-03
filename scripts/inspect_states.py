import re
c = open('src/components/AiLab.jsx', encoding='utf-8').read()
matches = list(re.finditer(r'const\s+\[([a-zA-Z0-9_]+),\s*([a-zA-Z0-9_]+)\]\s*=\s*useState\(([^)]*)\)', c))
print(f"Total useState hooks: {len(matches)}")
for m in matches:
    print(f"  {m.group(1)} = useState({m.group(3)})")
