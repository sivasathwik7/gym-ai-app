with open('paragraphs.txt', 'r', encoding='utf-8') as f:
    lines = f.readlines()

print(f"Total lines in paragraphs.txt: {len(lines)}")

# Let's write a script that outputs paragraph index + text line by line
with open('docx_full_dump.txt', 'w', encoding='utf-8') as f:
    for line in lines:
        f.write(line)

print("Saved docx_full_dump.txt")
