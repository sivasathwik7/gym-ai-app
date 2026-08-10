with open('paragraphs.txt', 'r', encoding='utf-8') as f:
    text = f.read()

paragraphs = text.split('--- P ')

current_block = []
blocks = []

for idx, p in enumerate(paragraphs):
    if not p.strip():
        continue
    lines = p.strip().split('\n')
    p_num = lines[0].split(' ---')[0]
    content = '\n'.join(lines[1:])
    
    # Check if docstring at start of paragraph or imports
    lines_content = [l.strip() for l in content.split('\n') if l.strip()]
    if lines_content:
        first = lines_content[0]
        if first.startswith('"""') or (first.startswith('from app.') and 'import' in first and len(current_block) > 5) or (first.startswith('import enum') and len(current_block) > 5):
            if current_block:
                blocks.append(current_block)
                current_block = []
    current_block.append((p_num, content))

if current_block:
    blocks.append(current_block)

print(f"Found {len(blocks)} distinct code blocks/files:")
for b_idx, block in enumerate(blocks):
    first_p = block[0]
    print(f"\n--- Block {b_idx+1} (P {block[0][0]} to P {block[-1][0]}) ---")
    print(block[0][1][:200])
