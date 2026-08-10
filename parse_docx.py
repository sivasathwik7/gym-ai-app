import zipfile
import xml.etree.ElementTree as ET

z = zipfile.ZipFile('gym app.docx')
doc = ET.fromstring(z.read('word/document.xml'))

paragraphs = []
for p in doc.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p'):
    text = ''.join(node.text for node in p.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t') if node.text)
    paragraphs.append(text)

with open('paragraphs.txt', 'w', encoding='utf-8') as f:
    for idx, p in enumerate(paragraphs):
        f.write(f"--- P {idx} ---\n{p}\n")

print(f"Saved {len(paragraphs)} paragraphs to paragraphs.txt")
