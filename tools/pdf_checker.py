import fitz
import sys
import re
from collections import Counter

def check_pdf(filename, lang="en"):
    doc = fitz.open(filename)
    text = ""
    for page in doc:
        text += page.get_text()
    
    issues = []
    
    # 1. Check sections
    sections = [
        "1. User details" if lang=="en" else "1. ", # Need to check tamil headers
        "2. Charts",
        "3. Prasna",
        "4. Planet",
        "5. Dasha",
        "6. ",
        "7. ",
        "8. ",
        "9. ",
        "10. ",
        "11. "
    ]
    # Let's just find "1. ", "2. ", etc. and ensure they appear in order
    section_matches = []
    for i in range(1, 12):
        match = re.search(rf"\b{i}\.\s+[A-Za-z\u0B80-\u0BFF]+", text)
        if match:
            section_matches.append((i, match.start()))
        else:
            issues.append(f"Section {i} missing")
    
    if section_matches != sorted(section_matches, key=lambda x: x[1]):
        issues.append("Sections out of order")
        
    # 2. PlanetName.
    if "PlanetName." in text:
        issues.append("Found 'PlanetName.' placeholder")
        
    # 3. Template repeats
    # Split by periods, ignoring short phrases
    sentences = [s.strip() for s in text.split('.') if len(s.strip()) > 30]
    counts = Counter(sentences)
    repeats = {s: c for s, c in counts.items() if c > 3}
    if repeats:
        issues.append(f"Template repeats found: {list(repeats.items())[:5]}")
        
    # 4. Font checking for Tamil
    if lang == "ta":
        # check for standard missing chars
        if chr(0) in text or chr(65533) in text:
            issues.append("Found missing/replacement characters in Tamil text")

    print(f"--- {filename} ---")
    print(f"Pages: {len(doc)}")
    if issues:
        for issue in issues:
            print(f"ISSUE: {issue}")
    else:
        print("All basic checks passed.")

check_pdf("reports/real_sreegeethesh_en.pdf", "en")
check_pdf("reports/real_sreegeethesh_ta.pdf", "ta")
