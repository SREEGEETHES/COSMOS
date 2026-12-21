import PyPDF2
import re
from collections import Counter

def get_sentence_templates(text):
    # Split into sentences
    sentences = re.split(r'[.!?]\s+', text)
    templates = []
    for s in sentences:
        s = s.strip()
        if not s: continue
        # Replace numbers
        s = re.sub(r'\d+', 'NUM', s)
        # Replace common planet names
        planets = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu']
        for p in planets:
            s = s.replace(p, 'PLANET')
        # Replace Rasi names
        rasis = ['Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo', 'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces']
        for r in rasis:
            s = s.replace(r, 'RASI')
        templates.append(s)
    return templates

def check_repeats(path):
    print(f"Checking repeats in {path}...")
    reader = PyPDF2.PdfReader(path)
    full_text = ""
    for page in reader.pages:
        full_text += page.extract_text() + "\n"
    
    templates = get_sentence_templates(full_text)
    counts = Counter(templates)
    
    repeated = [(t, c) for t, c in counts.items() if c > 3]
    if repeated:
        print(f"  Found {len(repeated)} templates repeated more than 3 times.")
        for t, c in sorted(repeated, key=lambda x: x[1], reverse=True)[:5]:
            print(f"    ({c} times): {t}")
    else:
        print("  No template repeats found.")

check_repeats("reports/real_sreegeethesh_en.pdf")
