import fitz
import unicodedata

def check_chars(path):
    doc = fitz.open(path)
    chars = set()
    null_count = 0
    for page in doc:
        text = page.get_text()
        for c in text:
            if c == '\x00':
                null_count += 1
            chars.add(c)
    
    print(f"File: {path}")
    print(f"Null character count: {null_count}")
    # print(f"Unique characters: {''.join(sorted(list(chars)))}")
    
    # Check if some common Tamil characters are missing
    tamil_test = "ஜோதிட பிரபஞ்சம்"
    missing = []
    for c in tamil_test:
        if c not in chars:
            missing.append(f"{c} ({hex(ord(c))})")
    if missing:
        print(f"Missing expected Tamil characters: {', '.join(missing)}")
    else:
        print("All test Tamil characters found.")

check_chars("reports/real_sreegeethesh_ta.pdf")
