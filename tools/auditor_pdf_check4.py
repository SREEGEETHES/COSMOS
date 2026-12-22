import fitz

doc = fitz.open('reports/real_sreegeethesh_en.pdf')
text_content = ""
for page_num in range(len(doc)):
    text_content += doc.load_page(page_num).get_text() + "\n"

print("Checking for 'Chara Karakas' in text...")
lines = text_content.split('\n')
for i, line in enumerate(lines):
    if 'Chara Karakas' in line or 'chara karaka' in line.lower() or line.startswith('6.'):
        print(f"Line {i}: {line}")
