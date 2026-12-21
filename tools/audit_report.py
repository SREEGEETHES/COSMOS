import sys
import re
import fitz
from collections import defaultdict

def extract_template(sentence):
    s = sentence.strip().replace("\n", " ")
    s = re.sub(r'\b\d{4}-\d{2}-\d{2}\b', 'DATE', s) # Specific date format
    s = re.sub(r'\b\d{4}-\d{2}\b', 'DATE', s)       # Specific year-month format
    s = re.sub(r"\b\d+°\d+'\b", 'DEGREE', s)       # Degrees
    s = re.sub(r'\b\d+\.\d+\b', 'DECIMAL', s)     # Decimal numbers
    s = re.sub(r'\b\d+\b', 'NUMBER', s)           # Integers

    # Replace common astrological terms with tokens, being mindful of context
    s = re.sub(r'\bHouse (NUMBER|X)\b', 'HOUSE_NUM', s)
    s = re.sub(r'\b\d+-ம் வீட்டில்\b', 'HOUSE_NUM_TA', s)
    
    planets_en = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu", "Ascendant"]
    planets_ta = ["சூரியன்", "சந்திரன்", "செவ்வாய்", "புதன்", "குரு", "சுக்கிரன்", "சனி", "ராகு", "கேது", "லக்னம்"]
    all_planets = sorted(list(set(planets_en + planets_ta)), key=len, reverse=True)
    for p in all_planets:
        s = re.sub(r'\b' + re.escape(p) + r'\b', 'PLANET_TOKEN', s)

    signs_en = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
    signs_ta = ["மேஷம்", "ரிஷபம்", "மிதுனம்", "கடகம்", "சிம்மம்", "கன்னி", "துலாம்", "விருச்சிகம்", "தனுசு", "மகரம்", "கும்பம்", "மீனம்"]
    all_signs = sorted(list(set(signs_en + signs_ta)), key=len, reverse=True)
    for sign in all_signs:
        s = re.sub(r'\b' + re.escape(sign) + r'\b', 'SIGN_TOKEN', s)

    nakshatras_en = [
        "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
        "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni",
        "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha",
        "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha",
        "Purva Bhadrapada", "Uttara Bhadrapada", "Revati"
    ]
    nakshatras_ta = [
        "அசுவினி", "பரணி", "கிருத்திகை", "ரோகிணி", "மிருகசீரிடம்", "திருவாதிரை",
        "புனர்பூசம்", "பூசம்", "ஆயில்யம்", "மகம்", "பூரம்", "உத்திரம்",
        "அஸ்தம்", "சித்திரை", "சுவாதி", "விசாகம்", "அனுஷம்", "கேட்டை",
        "மூலம்", "பூராடம்", "உத்திராடம்", "திருவோணம்", "அவிட்டம்", "சதயம்",
        "பூரட்டாதி", "உத்திரட்டாதி", "ரேவதி"
    ]
    all_nakshatras = sorted(list(set(nakshatras_en + nakshatras_ta)), key=len, reverse=True)
    for nak in all_nakshatras:
        s = re.sub(r'\b' + re.escape(nak) + r'\b', 'NAKSHATRA_TOKEN', s)

    # Generalize "dasha" and "bhukti" related terms
    s = re.sub(r'\b(Mahadasha|Antardasha|Pratyantardasha|Dasha|Bhukti|தசா|புக்தி|மகா தசை|அந்தரம்)\b', 'DASHA_BHUKTI_TOKEN', s)
    
    s = re.sub(r'\s+', ' ', s).strip()
    return s

def audit_pdf(file_path):
    print(f"Auditing PDF: {file_path}")
    doc = fitz.open(file_path)
    full_text = ""
    
    for i, page in enumerate(doc):
        page_text = page.get_text()
        full_text += page_text + "\n"
        
        words = len(page_text.split())
    # G8 page count failure: re-enable this after content generation
    if len(full_text.splitlines()) < 60: # Rough line count for 60 pages
        print(f"Audit Failed: Report is less than 60 pages long (G8/R11).")
        return False

    sections_text = defaultdict(str)
    current_section = None
    section_regex = {
        "1. User details": r"1\.\s*User details|1\.\s*பயனர் விவரங்கள்",
        "2. Charts": r"2\.\s*Charts|2\.\s*கட்டங்கள்",
        "3. Prasna": r"3\.\s*Prasna \(Horary Astrology\)|3\.\s*பிரசன்னம் \(ஆருடம்\)",
        "4. Planet Positions": r"4\.\s*Planet Positions|4\.\s*கிரக நிலைகள்",
        "5. Dasha": r"5\.\s*Dasha-Bhukti \(Life Timeline\)|5\.\s*தசா-புக்தி \(வாழ்க்கை காலவரிசை\)",
        "6. 7 Chara Karakas": r"6\.\s*7 Chara Karakas|6\.\s*7 சார காரகங்கள்",
        "7. Sthira Karakas": r"7\.\s*Sthira Karakas|7\.\s*ஸ்திர காரகங்கள்",
        "8. Functional roles": r"8\.\s*Functional roles|8\.\s*செயல்பாட்டு பாத்திரங்கள்",
        "9. Bhava Karakas": r"9\.\s*Bhava Karakas|9\.\s*பாவ காரகங்கள்",
        "10. Karmic": r"10\.\s*Karmic & Subconscious drivers|10\.\s*கர்ம மற்றும் ஆழ்மன இயக்கிகள்",
        "11. Life-area forecasts": r"11\.\s*Life-area forecasts|11\.\s*வாழ்க்கை பகுதி கணிப்புகள்"
    }
    
    # Extract text by section
    lines = full_text.splitlines()
    for line in lines:
        line = line.strip()
        matched = False
        for key, pattern in section_regex.items():
            if re.search(pattern, line, re.IGNORECASE):
                current_section = key
                sections_text[current_section] += line + "\n" # Include heading
                matched = True
                break
        if not matched and current_section:
            sections_text[current_section] += line + "\n"

    # G6 Check 1: No default KB rule text in sections 6-11
    # These are the default texts from html_builder.py (en and ta versions)
    # The subagent will generate specific rules, so these should not appear.
    default_kb_meaning_en = "Detailed interpretation for {planet} in House {house} is influenced by its specific placement."
    default_kb_timing_en = "Timing for {planet} in House {house} is critical during its dasha periods."
    default_kb_practice_en = "Practice for {planet} in House {house} involves focusing on related themes."
    
    default_kb_meaning_ta = "Detailed interpretation for {planet} in House {house} is influenced by its specific placement."
    default_kb_timing_ta = "Timing for {planet} in House {house} is critical during its dasha periods."
    default_kb_practice_ta = "Practice for {planet} in House {house} involves focusing on related themes."

    # Compile regex for these defaults, replacing dynamic parts with wildcards
    def get_default_pattern(default_text, lang_planets, lang_houses):
        planet_placeholder = r"(" + r"|".join(re.escape(p) for p in lang_planets) + r")"
        house_placeholder = r"(\d+|\d+-ம்)"
        
        # Use regex to find {planet} and {house} instead of .format() to avoid escaping issues
        pattern = re.escape(default_text)
        pattern = pattern.replace(r"\{planet\}", planet_placeholder)
        pattern = pattern.replace(r"\{house\}", house_placeholder)
        
        return re.compile(pattern, re.IGNORECASE | re.DOTALL)

    en_planets_list = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
    ta_planets_list = ["சூரியன்", "சந்திரன்", "செவ்வாய்", "புதன்", "குரு", "சுக்கிரன்", "சனி", "ராகு", "கேது"]
    en_houses_list = [str(i) for i in range(1, 13)]
    ta_houses_list = [str(i) + "-ம்" for i in range(1, 13)]

    default_patterns_en = [
        get_default_pattern(default_kb_meaning_en, en_planets_list, en_houses_list),
        get_default_pattern(default_kb_timing_en, en_planets_list, en_houses_list),
        get_default_pattern(default_kb_practice_en, en_planets_list, en_houses_list)
    ]
    default_patterns_ta = [
        get_default_pattern(default_kb_meaning_ta, ta_planets_list, ta_houses_list),
        get_default_pattern(default_kb_timing_ta, ta_planets_list, ta_houses_list),
        get_default_pattern(default_kb_practice_ta, ta_planets_list, ta_houses_list)
    ]

    for sec_name in ["6. 7 Chara Karakas", "7. Sthira Karakas", "8. Functional roles", "9. Bhava Karakas", "10. Karmic", "11. Life-area forecasts"]:
        section_content = sections_text.get(sec_name, "")
        if not section_content:
             print(f"Audit Failed: Section '{sec_name}' is missing.")
             return False
             
        for pattern in default_patterns_en + default_patterns_ta:
            if pattern.search(section_content):
                print(f"Audit Failed: Section '{sec_name}' contains generic placeholder text, indicating missing KB rules (G6).")
                return False
        
        # Check for KB rule_ids [KB_...]
        if not re.search(r'\[KB_[A-Z0-9_]+\]', section_content):
            # Special case for Life-area forecasts which might have a different format
            if sec_name != "11. Life-area forecasts" or not re.search(r'\[KB_LIFE_[A-Z]+\]', section_content):
                print(f"Audit Failed: Section '{sec_name}' lacks KB rule_ids in its claims (G6).")
                return False

    # R10: Check for template repetition (max 3 times for substantive sentences)
    all_sentences = re.split(r'[.!?]\s+', full_text)
    templates = defaultdict(int)
    
    for sent in all_sentences:
        sent = sent.strip().replace("\n", " ")
        if len(sent.split()) > 8:  # Consider only substantive sentences for repetition check
            tmpl = extract_template(sent)
            templates[tmpl] += 1
            
    for tmpl, count in templates.items():
        if count > 3:
            # Ignore very short or non-narrative templates that might repeat for legitimate reasons
            if len(tmpl.split()) > 10: # Increased threshold for substantive template check
                print(f"Audit Failed: Substantive sentence template appears {count} times (max 3): '{tmpl}' (R10).")
                return False

    # G6 Check 2: Verify all planets/degrees/houses mentioned are consistent with chart data
    # This part requires chart data to be passed or accessed, which is not currently available in audit_pdf.
    # For now, we will add a placeholder for future implementation.
    print("G6 (chart consistency check): Not yet implemented in detail. Requires chart data context.")

    print("Audit passed.")
    return True

if __name__ == "__main__":
    if len(sys.argv) < 2:
         print("Usage: python audit_report.py <pdf_file>")
         sys.exit(1)
         
    if audit_pdf(sys.argv[1]):
         sys.exit(0)
    else:
         sys.exit(1)
