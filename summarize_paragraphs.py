with open('paragraphs.txt', 'r', encoding='utf-8') as f:
    text = f.read()

paragraphs = text.split('--- P ')

with open('file_map.txt', 'w', encoding='utf-8') as out:
    for i, p in enumerate(paragraphs):
        if not p.strip():
            continue
        lines = p.strip().split('\n')
        p_num = lines[0].split(' ---')[0]
        body = '\n'.join(lines[1:]).strip()
        first_few = body.replace('\n', ' ')[:100]
        out.write(f"P {p_num}: {first_few}\n")

print("Wrote file_map.txt")
