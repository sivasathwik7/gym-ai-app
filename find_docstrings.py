with open('paragraphs.txt', 'r', encoding='utf-8') as f:
    text = f.read()

paras = text.split('--- P ')
for p in paras:
    if '"""' in p:
        lines = p.strip().split('\n')
        p_num = lines[0]
        body = '\n'.join(lines[1:])
        print(f"P {p_num}:\n{body[:200]}\n---")
