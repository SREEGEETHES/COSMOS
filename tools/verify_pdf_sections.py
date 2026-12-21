import sys
from PyPDF2 import PdfReader

def verify_sections(path):
    reader = PdfReader(path)
    full_text = ""
    for page in reader.pages:
        full_text += page.extract_text() + "\n"
    
    sections = [
        "1. User details",
        "2. Charts",
        "3. Prasna",
        "4. Planet Positions",
        "5. Dasha-Bhukti",
        "6. 7 Chara Karakas",
        "7. Sthira Karakas",
        "8. Functional roles",
        "9. Bhava Karakas",
        "10. Karmic & Subconscious drivers",
        "11. Life-area forecasts",
    ]
    
    missing = []
    for sec in sections:
        if sec.lower() not in full_text.lower():
            missing.append(sec)
                
    if missing:
        print(f"Missing sections in {path}: {missing}")
    else:
        print(f"All 11 sections found in {path}")

verify_sections("tests/screenshots/report_en.pdf")
