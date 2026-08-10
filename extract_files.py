import os

with open('paragraphs.txt', 'r', encoding='utf-8') as f:
    text = f.read()

paragraphs = text.split('--- P ')

p_dict = {}
for p in paragraphs:
    if not p.strip():
        continue
    lines = p.strip().split('\n')
    p_num = int(lines[0].split(' ---')[0])
    body = '\n'.join(lines[1:])
    p_dict[p_num] = body

def get_text_range(start_p, end_p):
    lines = []
    for i in range(start_p, end_p + 1):
        if i in p_dict:
            lines.append(p_dict[i])
    return '\n'.join(lines)

files_map = {
    'app/services/trainer_ai.py': (0, 230),
    'app/services/pr_tracker.py': (231, 303),
    'app/services/calculations.py': (304, 411),
    'app/schemas/user.py': (412, 518),
    'app/schemas/workout.py': (519, 630),
    'app/schemas/nutrition.py': (631, 761),
    'app/models/user.py': (762, 874),
    'app/models/workout.py': (875, 1026),
    'app/models/progress.py': (1027, 1089),
    'app/models/nutrition.py': (1090, 1208),
    'app/models/__init__.py': (1209, 1225),
}

for path, (start_p, end_p) in files_map.items():
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    content = get_text_range(start_p, end_p)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content.strip() + '\n')
    print(f"Created {path} ({len(content)} chars, lines {start_p}-{end_p})")
