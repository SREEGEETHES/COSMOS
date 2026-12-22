import fitz
import re
import os
from collections import defaultdict

def extract_template(sentence):
    s = sentence.strip().replace("\n", " ")
    # Replace dates
    s = re.sub(r'\b\d{4}-\d{2}-\d{2}\b', 'DATE', s) 
    s = re.sub(r'\b\d{4}-\d{2}\b', 'DATE', s)       
    # Replace degrees
    s = re.sub(r"\b\d+°\d+'\b", 'DEGREE', s)       
    # Replace numbers (houses, percentages, etc.)
    s = re.sub(r'\b\d+\.\d+\b', 'DECIMAL', s)     
    s = re.sub(r'\b\d+\b', 'NUMBER', s)           
    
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

    # Also strip KB tags like [KB_...]
    s = re.sub(r'\[KB_[A-Z0-9_]+\]', '', s)

    s = re.sub(r'\s+', ' ', s).strip()
    return s

def verify_report(file_path, lang='en'):
    print(f"\n--- Verifying {file_path} ---")
    doc = fitz.open(file_path)
    page_count = len(doc)
    
    full_text = ""
    for i in range(page_count):
        page = doc[i]
        full_text += page.get_text() + "\n"

    # Check for 'PlanetName.'
    if 'PlanetName.' in full_text:
        print("FAIL: 'PlanetName.' placeholder found!")
    else:
        print("PASS: No 'PlanetName.' placeholder found.")

    # Check section order
    section_regex = {
        1: r"1\.\s*User details|1\.\s*பயனர் விவரங்கள்",
        2: r"2\.\s*Charts|2\.\s*கட்டங்கள்",
        3: r"3\.\s*Prasna \(Horary Astrology\)|3\.\s*பிரசன்னம் \(ஆருடம்\)",
        4: r"4\.\s*Planet Positions|4\.\s*கிரக நிலைகள்",
        5: r"5\.\s*Dasha-Bhukti \(Life Timeline\)|5\.\s*தசா-புக்தி \(வாழ்க்கை காலவரிசை\)",
        6: r"6\.\s*7 Chara Karakas|6\.\s*7 சார காரகங்கள்",
        7: r"7\.\s*Sthira Karakas|7\.\s*ஸ்திர காரகங்கள்",
        8: r"8\.\s*Functional roles|8\.\s*செயல்பாட்டு பாத்திரங்கள்",
        9: r"9\.\s*Bhava Karakas|9\.\s*பாவ காரகங்கள்",
        10: r"10\.\s*Karmic & Subconscious drivers|10\.\s*கர்ம மற்றும் ஆழ்மன இயக்கிகள்",
        11: r"11\.\s*Life-area forecasts|11\.\s*வாழ்க்கை பகுதி கணிப்புகள்"
    }

    found_sections = []
    lines = full_text.splitlines()
    for line in lines:
        for num, pattern in section_regex.items():
            if re.search(pattern, line, re.IGNORECASE):
                if not found_sections or found_sections[-1] != num:
                    found_sections.append(num)

    expected_order = list(range(1, 12))
    filtered_sections = [s for s in found_sections if s in expected_order]
    
    current = 0
    actual = []
    for s in filtered_sections:
        if current < len(expected_order) and s == expected_order[current]:
            actual.append(s)
            current += 1
            
    if actual == expected_order:
        print("PASS: All 11 sections appear in exact order.")
    else:
        print(f"FAIL: Section order mismatch. Found sequence: {actual}")

    # Check template repetition
    # Split by common sentence terminators and label prefixes like "MEANING:"
    parts = re.split(r'[.!?]\s+|MEANING:\s+|TIMING:\s+|PRACTICE:\s+|FACT:\s+|SEEN BY:\s+', full_text)
    templates = defaultdict(int)
    reps = defaultdict(list)
    
    for p in parts:
        p = p.strip().replace("\n", " ")
        if len(p.split()) > 6: 
            tmpl = extract_template(p)
            templates[tmpl] += 1
            reps[tmpl].append(p)
            
    found_reps = False
    for tmpl, count in templates.items():
        if count > 3:
            print(f"FAIL: Template repeats {count} times (max 3):")
            print(f"  Template: '{tmpl}'")
            print(f"  Example 1: '{reps[tmpl][0]}'")
            print(f"  Example 2: '{reps[tmpl][1]}'")
            found_reps = True
            
    if not found_reps:
        print("PASS: No substantive template repeats > 3 times.")

if __name__ == "__main__":
    verify_report("reports/real_sreegeethesh_en.pdf", 'en')
    verify_report("reports/real_sreegeethesh_ta.pdf", 'ta')
