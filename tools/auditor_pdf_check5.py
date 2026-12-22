import fitz
import re

doc = fitz.open('reports/real_sreegeethesh_ta.pdf')
text_content = ""
for page_num in range(len(doc)):
    text_content += doc.load_page(page_num).get_text() + "\n"

lines = text_content.split('\n')
for line in lines:
    line = line.strip()
    if re.match(r'^\d+\.\s+', line) and len(line) < 60:
        print(line)
