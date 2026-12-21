import fitz
import json
import os
import re
from collections import Counter

def audit_pdf(path, lang='en'):
    doc = fitz.open(path)
    text = ""
    for page in doc:
        text += page.get_text()

    issues = []

    # 1. 11 sections in order
    # Sections as defined in SPEC.md:
    # 1. User details
    # 2. Charts
    # 3. Prasna
    # 4. Planet Positions table
    # 5. Dasha-Bhukti
    # 6. The 7 Chara Karakas
    # 7. Sthira Karakas
    # 8. Functional roles
    # 9. Bhava Karakas
    # 10. Karmic & Subconscious drivers
    # 11. Life-area forecasts
    
    sections_en = [
        "User details",
        "Charts",
        "Prasna",
        "Planet Positions",
        "Dasha-Bhukti",
        "7 Chara Karakas",
        "Sthira Karakas",
        "Functional roles",
        "Bhava Karakas",
        "Karmic & Subconscious",
        "Life-area forecasts"
    ]
    
    # Tamil headers might be different if localized. Let's see what they are.
    # Based on SPEC.md, it should be localized.
    # But Iteration 2 report said it's mostly in English.
    
    found_sections = []
    for s in sections_en:
        if s.lower() in text.lower():
            found_sections.append(s)
            
    print(f"Found sections in {path}: {found_sections}")
    if len(found_sections) < 11:
        issues.append(f"Missing sections in {path}: Expected 11, found {len(found_sections)}")
    
    # Check order
    indices = [text.lower().find(s.lower()) for s in found_sections if text.lower().find(s.lower()) != -1]
    if indices != sorted(indices):
        issues.append(f"Sections out of order in {path}")

    # 2. No 'PlanetName.' strings
    if 'PlanetName.' in text:
        issues.append(f"'PlanetName.' string found in {path}")

    # 3. No template repeats >3 times
    # This is tricky. Let's look for repeated paragraphs or long sentences.
    lines = [line.strip() for line in text.split('\n') if len(line.strip()) > 30]
    counts = Counter(lines)
    repeated = [line for line, count in counts.items() if count > 3]
    if repeated:
        issues.append(f"Templates repeated >3 times in {path}: {len(repeated)} instances found.")
        # for r in repeated[:3]:
        #    print(f"Repeated line ({counts[r]} times): {r[:100]}...")

    # 4. Page count
    if len(doc) < 60:
        issues.append(f"Page count too low in {path}: {len(doc)} pages, expected >= 60")

    return issues, text

en_issues, en_text = audit_pdf("reports/real_sreegeethesh_en.pdf", 'en')
ta_issues, ta_text = audit_pdf("reports/real_sreegeethesh_ta.pdf", 'ta')

print("\n--- English Issues ---")
for i in en_issues: print(i)

print("\n--- Tamil Issues ---")
for i in ta_issues: print(i)

# Snippet of Tamil text to check localization
print("\n--- Tamil Report Snippet ---")
print(ta_text[:2000])
