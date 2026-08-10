with open('paragraphs.txt', 'r', encoding='utf-8') as f:
    text = f.read()

paragraphs = text.split('--- P ')

def get_p(index):
    for p in paragraphs:
        if p.startswith(f"{index} ---"):
            return p.split('\n', 1)[1].rstrip()
    return ""

print("P 0 to P 10:")
for i in range(11):
    print(f"--- P {i} ---")
    print(get_p(i))
