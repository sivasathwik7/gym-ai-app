with open('paragraphs.txt', 'r', encoding='utf-8') as f:
    text = f.read()

paras = text.split('--- P ')
for p in paras:
    lines = p.strip().split('\n')
    p_num = lines[0]
    body = '\n'.join(lines[1:])
    if 'is_verified' in body or 'username' in body or 'is_active' in body:
        print(f"P {p_num}:")
        print(body[:300])
        print("---")
