import fitz
import re
import collections

def audit_pdf(path, lang='en'):
    doc = fitz.open(path)
    full_text = ""
    for page in doc:
        full_text += page.get_text()
    
    issues = []
    
    # Check for 'PlanetName.'
    if 'PlanetName.' in full_text:
        issues.append(f"Found 'PlanetName.' strings in {path}")
    
    # Check for NULL characters (often indicator of font issues)
    null_chars = full_text.count('\u0000')
    if null_chars > 0:
        issues.append(f"Found {null_chars} NULL characters in {path} (Tamil font rendering issue)")

    # Verify 11 sections in order
    en_sections = [
        "User details",
        "Charts",
        "Prasna",
        "Planet Positions",
        "Dasha-Bhukti",
        "7 Chara Karakas",
        "Sthira Karakas",
        "Functional roles",
        "Bhava Karakas",
        "Karmic இயக்கிகள்",
        "வாழ்க்கை பகுதி"
    ]
    ta_sections = [
        "பயனர் விவரங்கள்",
        "கட்டங்கள்",
        "பிரசன்னம்",
        "கிரக நிலைகள்",
        "தசா-புக்தி",
        "சார காரகங்கள்",
        "ஸ்திர காரகங்கள்",
        "செயல்பாட்டு பாத்திரங்கள்",
        "பாவ காரகங்கள்",
        "கர்ம இயக்கிகள்",
        "வாழ்க்கை பகுதி"
    ]
    
    sections = en_sections if lang == 'en' else ta_sections

    last_pos = -1
    for i, pattern in enumerate(sections):
        match = re.search(pattern, full_text, re.IGNORECASE)
        if match:
            if match.start() < last_pos:
                issues.append(f"Section '{pattern}' out of order in {path}")
            last_pos = match.start()
        else:
            issues.append(f"Section '{pattern}' missing in {path}")

    # Template repetition check
    # We look for repeated sentences/paragraphs
    # Split by common sentence endings
    sentences = re.split(r'[.!?]\s+', full_text)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 40]
    counts = collections.Counter(sentences)
    for s, count in counts.items():
        if count > 3:
            issues.append(f"Template repeated {count} times in {path}: '{s[:100]}...'")

    return issues, full_text

en_issues, en_text = audit_pdf('reports/real_sreegeethesh_en.pdf', 'en')
ta_issues, ta_text = audit_pdf('reports/real_sreegeethesh_ta.pdf', 'ta')

print("ENGLISH ISSUES:")
if not en_issues: print("None")
for issue in en_issues:
    print(f"- {issue}")

print("\nTAMIL ISSUES:")
if not ta_issues: print("None")
for issue in ta_issues:
    print(f"- {issue}")

# Check Tamil localization
en_words = re.findall(r'[a-zA-Z]{4,}', ta_text)
if len(en_words) > 100:
    print(f"\nWarning: Tamil report has {len(en_words)} English words, likely failed localization.")
    # Print some examples
    print(f"Sample English words: {en_words[:20]}")
