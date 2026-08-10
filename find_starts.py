with open('paragraphs.txt', 'r', encoding='utf-8') as f:
    text = f.read()

paragraphs = text.split('--- P ')

parsed_p = []
for p in paragraphs:
    if not p.strip():
        continue
    lines = p.strip().split('\n')
    p_num = int(lines[0].split(' ---')[0])
    body = '\n'.join(lines[1:])
    parsed_p.append((p_num, body))

# Order by p_num
parsed_p.sort(key=lambda x: x[0])

# Let's inspect paragraphs with imports, docstrings, class definitions, enum, Base
for idx, body in parsed_p:
    if body.startswith('"""') or body.startswith('from ') or body.startswith('import ') or body.startswith('# ---') or 'file:' in body.lower() or 'app/' in body.lower():
        print(f"P {idx:4d}: {body[:80]}")
