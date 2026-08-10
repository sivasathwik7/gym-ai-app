with open('paragraphs.txt', 'r', encoding='utf-8') as f:
    text = f.read()

paragraphs = text.split('--- P ')

print(f"Total paragraphs parsed: {len(paragraphs)}")

# Let's search for filenames, headers, paths, or code snippets
for i, p in enumerate(paragraphs):
    if not p.strip():
        continue
    lines = p.strip().split('\n')
    p_num = lines[0].split(' ---')[0]
    body = '\n'.join(lines[1:]).strip()
    
    # Check if header contains path or file name or python code
    if any(term in body for term in ['.py', 'app/', 'FastAPI', 'Router', 'Base', 'import ', 'class ', 'def ']):
        # Check first line of body
        first_line = body.split('\n')[0]
        if len(first_line) > 0:
            print(f"P {p_num}: {first_line[:100]}")
