import fitz
import re

def debug_sections(path):
    doc = fitz.open(path)
    full_text = ""
    for page in doc:
        full_text += page.get_text() + "\n"
        
    pattern = r"6\.\s*7 Chara Karakas"
    match = re.search(pattern, full_text, re.IGNORECASE)
    if match:
        print(f"Matched Section 6: '{match.group(0)}'")
    else:
        print("Failed to match Section 6")
        # Print a slice of text where it might be
        idx = full_text.find("6. ")
        if idx != -1:
            print(f"Context: {full_text[idx:idx+50]}")

if __name__ == "__main__":
    debug_sections("reports/real_sreegeethesh_en.pdf")
