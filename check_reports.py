import fitz
import re

def check_r_rules(file_path, lang='en'):
    doc = fitz.open(file_path)
    full_text = ""
    for page in doc:
        full_text += page.get_text() + "\n"
    
    issues = []
    
    # R2: Enum names like SUN, MOON (all caps)
    planets = ["SUN", "MOON", "MARS", "MERCURY", "JUPITER", "VENUS", "SATURN", "RAHU", "KETU"]
    for p in planets:
        if re.search(r'\b' + p + r'\b', full_text):
            # Check if it's not a common acronym
            issues.append(f"R2 Violation: Enum name {p} found in {file_path}")
            
    # R12: Tamil report mostly in English
    if lang == 'ta':
        # Check for frequent English words that shouldn't be there in a translated report
        english_words = ["Regarding", "sits in", "within House", "seen by", "influenced by", "Planet", "House", "Degree"]
        found_en = []
        for word in english_words:
            if word.lower() in full_text.lower():
                found_en.append(word)
        if len(found_en) > 3:
            issues.append(f"R12 Violation: Tamil report contains too much English: {found_en}")

    # R11: Page count >= 60
    if len(doc) < 60:
        issues.append(f"R11 Violation: Page count is {len(doc)}, expected >= 60")
        
    # G8: Check for section presence
    sections = [
        "1. User details", "2. Charts", "3. Prasna", "4. Planet Positions", 
        "5. Dasha", "6. 7 Chara Karakas", "7. Sthira Karakas", 
        "8. Functional roles", "9. Bhava Karakas", "10. Karmic", "11. Life-area forecasts"
    ]
    ta_sections = [
        "1. பயனர் விவரங்கள்", "2. கட்டங்கள்", "3. பிரசன்னம்", "4. கிரக நிலைகள்",
        "5. தசா-புக்தி", "6. 7 சார காரகங்கள்", "7. ஸ்திர காரகங்கள்",
        "8. செயல்பாட்டு பாத்திரங்கள்", "9. பாவ காரகங்கள்", "10. கர்ம", "11. வாழ்க்கை பகுதி"
    ]
    
    check_sections = sections if lang == 'en' else ta_sections
    for sec in check_sections:
        if sec.lower() not in full_text.lower():
            issues.append(f"G8 Violation: Section {sec} missing in {file_path}")

    return issues

print("Checking EN report...")
en_issues = check_r_rules("reports/real_sreegeethesh_en.pdf", 'en')
for issue in en_issues:
    print(issue)

print("\nChecking TA report...")
ta_issues = check_r_rules("reports/real_sreegeethesh_ta.pdf", 'ta')
for issue in ta_issues:
    print(issue)
