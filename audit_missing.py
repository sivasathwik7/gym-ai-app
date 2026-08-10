import glob
import os

with open('paragraphs.txt', 'r', encoding='utf-8') as f:
    docx_text = f.read()

# Collect all python files in project
py_files = glob.glob('app/**/*.py', recursive=True)

print(f"Total project files: {len(py_files)}")

# Check mentions of modules in docx_text
import re
classes_in_docx = re.findall(r'class\s+([A-Za-z0-9_]+)', docx_text)
funcs_in_docx = re.findall(r'def\s+([A-Za-z0-9_]+)', docx_text)

print(f"Classes found in docx: {set(classes_in_docx)}")
print(f"Functions found in docx: {set(funcs_in_docx)}")

# Let's check which classes/functions might not be in our app
all_app_code = ""
for pf in py_files:
    with open(pf, 'r', encoding='utf-8') as f:
        all_app_code += f.read() + "\n"

missing_classes = [c for c in set(classes_in_docx) if c not in all_app_code]
missing_funcs = [fn for fn in set(funcs_in_docx) if fn not in all_app_code]

print("\n--- MISSING CLASSES FROM DOCX ---")
print(missing_classes)

print("\n--- MISSING FUNCTIONS FROM DOCX ---")
print(missing_funcs)
