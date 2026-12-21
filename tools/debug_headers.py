import fitz
import re

doc = fitz.open('reports/real_sreegeethesh_ta.pdf')
for i, page in enumerate(doc):
    text = page.get_text()
    # Print lines that look like headers (short, maybe uppercase or bold-ish)
    lines = [line.strip() for line in text.split('\n') if 0 < len(line.strip()) < 60]
    print(f"--- Page {i+1} ---")
    for line in lines[:20]:
        print(line)
    if i > 10: break # Just first 10 pages
