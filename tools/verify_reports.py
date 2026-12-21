import fitz
import os

def check_pdf(path):
    doc = fitz.open(path)
    page_count = len(doc)
    print(f"File: {path}")
    print(f"Page Count: {page_count}")
    
    null_count = 0
    for page in doc:
        text = page.get_text()
        null_count += text.count('\x00')
        null_count += text.count('\ufffd') # replacement char
        
    print(f"NULL/Invalid characters: {null_count}")
    
    # Check for Enum names
    found_enums = []
    for page in doc:
        text = page.get_text()
        for p in ["SUN", "MOON", "MARS", "MERCURY", "JUPITER", "VENUS", "SATURN", "RAHU", "KETU"]:
             if f" {p} " in text or f"({p})" in text:
                 found_enums.append(p)
                 
    if found_enums:
        print(f"Found potential Enum names: {list(set(found_enums))}")
    else:
        print("No Enum names found.")

if __name__ == "__main__":
    check_pdf("reports/real_sreegeethesh_en.pdf")
    check_pdf("reports/real_sreegeethesh_ta.pdf")
