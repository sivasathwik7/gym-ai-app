import zipfile
import xml.etree.ElementTree as ET

z = zipfile.ZipFile('gym app.docx')
doc = ET.fromstring(z.read('word/document.xml'))

all_p = []
for idx, p in enumerate(doc.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p')):
    t = ''.join(node.text for node in p.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t') if node.text)
    all_p.append((idx, t))

# Let's search for imports, headers, empty lines separating files
for idx, text in all_p:
    if text.startswith('import ') or text.startswith('from ') or text.startswith('"""') or text.startswith('#') or 'BaseModel' in text or 'class ' in text or 'def ' in text:
        # Check if previous paragraph was empty or had many spaces
        prev_text = all_p[idx-1][1] if idx > 0 else ""
        if not prev_text.strip():
            print(f"--- GAP BEFORE P {idx} ---")
            print(text[:120])
