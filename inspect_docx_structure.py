import zipfile
import xml.etree.ElementTree as ET

z = zipfile.ZipFile('gym app.docx')
doc = ET.fromstring(z.read('word/document.xml'))

# Let's inspect all paragraphs with their styles / heading text
for idx, p in enumerate(doc.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p')):
    text = ''.join(node.text for node in p.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t') if node.text)
    
    # check style
    pStyle = p.find('.//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}pStyle')
    style_val = pStyle.attrib.get('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val') if pStyle is not None else ''
    
    if text.strip():
        # Print headings or short text or lines starting with comments/docstrings/file paths
        if style_val or 'Heading' in style_val or '#' in text or '"""' in text or 'app' in text or len(text) < 60:
            print(f"[{idx}] (Style: {style_val}) {text[:100]}")
