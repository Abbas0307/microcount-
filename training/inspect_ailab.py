with open("src/components/AiLab.jsx", "r", encoding="utf-8") as f:
    lines = f.readlines()

for i in range(1319, 1450):
    print(f"{i+1}: {lines[i].strip()[:90]}")
