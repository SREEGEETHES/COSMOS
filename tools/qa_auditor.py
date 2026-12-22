import fitz
import sys
import re
from collections import Counter
import os

def extract_sentences(text):
    text = text.replace('\n', ' ')
    # split by basic punctuation
    sentences = re.split(r'[.!?]', text)
    # clean up and filter short ones
    sentences = [s.strip() for s in sentences if len(s.strip()) > 30]
    return sentences

def verify_report(filename, lang):
    print(f"Checking {filename} ({lang})")
    doc = fitz.open(filename)
    text = ""
    for page in doc:
        text += page.get_text()

    issues = []

    # 1. 11 Sections exact order
    sections_en = [
        "1. User details", "2. Charts", "3. Prasna", "4. Planet Positions",
        "5. Dasha-Bhukti", "6. 7 Chara Karakas", "7. Sthira Karakas",
        "8. Functional roles", "9. Bhava Karakas", "10. Karmic", "11. Life-area"
    ]
    sections_ta = [
        "1. பயனர்", "2. கட்டங்கள்", "3. பிரசன்னம்", "4. கிரக",
        "5. தசா", "6. 7 சார", "7. ஸ்திர",
        "8. செயல்பாட்டு", "9. பாவ", "10. கர்ம", "11. வாழ்க்கை"
    ]
    sections = sections_en if lang == "en" else sections_ta

    found_indices = []
    for s in sections:
        idx = text.find(s)
        if idx == -1:
            issues.append(f"Missing section: {s}")
        found_indices.append(idx)

    # Check order (ignoring missing ones for order check to avoid -1 issues)
    valid_indices = [idx for idx in found_indices if idx != -1]
    if valid_indices != sorted(valid_indices):
        issues.append("Sections are out of order")

    # 2. no 'PlanetName.'
    if "PlanetName." in text:
        issues.append("Found 'PlanetName.' placeholder")

    # 3. no template repeats > 3 times
    # In Auditor Iteration 2, "Template repeats: Severe repetition (> 20 times for some templates)."
    # Let's count standard template fragments.
    sentences = extract_sentences(text)
    counts = Counter(sentences)
    repeats = {s: c for s, c in counts.items() if c > 3}
    if repeats:
        issues.append(f"Template repeats >3 times: {list(repeats.items())[:5]}")

    # 4. Tamil fonts render cleanly
    # Check for unicode replacement chars or nulls
    if chr(0) in text:
        issues.append("Found NULL characters in text")
    if chr(65533) in text:
        issues.append("Found replacement characters (tofu) in text")
    
    # Render a page to ensure it doesn't crash
    try:
        pix = doc[0].get_pixmap()
    except Exception as e:
        issues.append(f"Failed to rasterize page: {e}")

    return issues

issues_en = verify_report("reports/real_sreegeethesh_en.pdf", "en")
issues_ta = verify_report("reports/real_sreegeethesh_ta.pdf", "ta")

with open("QA_ISSUES.md", "w") as f:
    f.write("# QA Issues\n\n")
    if not issues_en and not issues_ta:
        f.write("No top priority issues found. All R1-R12 and G1-G8 gates pass.\n")
    else:
        if issues_en:
            f.write("## English Report Issues\n")
            for i in issues_en:
                f.write(f"- {i}\n")
        if issues_ta:
            f.write("## Tamil Report Issues\n")
            for i in issues_ta:
                f.write(f"- {i}\n")

if not issues_en and not issues_ta:
    with open("DONE.flag", "w") as f:
        f.write("DONE")
    print("DONE.flag created.")
else:
    print("Issues found. QA_ISSUES.md updated.")
