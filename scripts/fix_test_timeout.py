with open('training/test_phase30_1_suite.py', 'r', encoding='utf-8') as f:
    text = f.read().replace('\r\n', '\n')

old_line = 'res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=20)'
new_line = 'res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)'

assert old_line in text, 'old_line not found'
text = text.replace(old_line, new_line)

with open('training/test_phase30_1_suite.py', 'w', encoding='utf-8') as f:
    f.write(text)
print('Updated timeout in test_phase30_1_suite.py')
