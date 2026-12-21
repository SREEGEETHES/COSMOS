import fitz
doc = fitz.open("reports/real_sreegeethesh_ta.pdf")
for i, page in enumerate(doc):
    text = page.get_text()
    if '\x00' in text:
        print(f"Page {i+1} has null characters.")
        # Find context
        idx = text.find('\x00')
        print(f"Context: {text[max(0, idx-10):idx+10].replace('\x00', '[NULL]')}")
        break
