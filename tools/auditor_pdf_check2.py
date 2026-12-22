import fitz
import re
import collections

doc = fitz.open('reports/real_sreegeethesh_en.pdf')
text_content = ""
for page_num in range(len(doc)):
    text_content += doc.load_page(page_num).get_text() + "\n"

sentences = [s.strip() for s in text_content.split('.') if len(s.strip()) > 30]
masked_sentences = []
for s in sentences:
    s = re.sub(r'\b(Sun|Moon|Mars|Mercury|Jupiter|Venus|Saturn|Rahu|Ketu)\b', 'PLANET_TOKEN', s, flags=re.IGNORECASE)
    s = re.sub(r'\b\d+\b', 'NUMBER', s)
    masked_sentences.append(s)
    
counts = collections.Counter(masked_sentences)
repeats = {k: v for k, v in counts.items() if v > 3}

for k, v in repeats.items():
    print(f"COUNT: {v}")
    print(f"TEXT: {k}")
    print("-" * 40)
