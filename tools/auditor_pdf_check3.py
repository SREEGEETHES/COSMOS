import fitz
import re

def check_sections(path):
    print(f"Checking sections in {path}...")
    doc = fitz.open(path)
    text_content = ""
    for page_num in range(len(doc)):
        text_content += doc.load_page(page_num).get_text() + "\n"
        
    # Find section headers
    # The headers are usually like "1. User Details", "2. Charts", etc.
    # Let's just print lines that start with a number followed by a dot and a space, and are short.
    lines = text_content.split('\n')
    for line in lines:
        line = line.strip()
        if re.match(r'^\d+\.\s+[A-Z]', line) and len(line) < 50:
            print(line)
            
check_sections('reports/real_sreegeethesh_en.pdf')
print("="*40)
check_sections('reports/real_sreegeethesh_ta.pdf')
