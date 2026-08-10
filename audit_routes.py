with open('paragraphs.txt', 'r', encoding='utf-8') as f:
    text = f.read()

import re

# Check all API route patterns in docx
routes = re.findall(r'@(?:router|app)\.(?:get|post|put|delete|patch)\(["\'](.*?)["\']', text)
print("Routes found in docx:")
for r in routes:
    print(" ", r)

# Check for any file sections
print("\n\nLines mentioning router/route/api:")
for i, line in enumerate(text.split('\n')):
    stripped = line.strip()
    if stripped.startswith('# ') and any(x in stripped.lower() for x in ['app/', '.py', 'router', 'route', 'api', 'endpoint']):
        print(f"L{i}: {stripped}")
