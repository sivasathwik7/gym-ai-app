with open('paragraphs.txt', 'r', encoding='utf-8') as f:
    text = f.read()

import re

# Let's inspect where imports, classes, functions, docstrings occur
paragraphs = text.split('--- P ')
for p in paragraphs:
    if not p.strip():
        continue
    lines = p.split('\n')
    header = lines[0]
    content = '\n'.join(lines[1:]).strip()
    if not content:
        continue
    # print first line of content if it looks like a module docstring or comment or import or class
    first_line = content.split('\n')[0]
    if first_line.startswith('"""') or first_line.startswith('#') or first_line.startswith('import') or first_line.startswith('from') or first_line.startswith('class'):
        print(f"P {header}: {first_line[:80]}")
